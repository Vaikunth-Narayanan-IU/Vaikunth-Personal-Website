from flask import Flask, render_template_string, send_file, request, redirect, url_for, flash, jsonify
import os
import uuid
from werkzeug.utils import secure_filename
from DAL import DatabaseAccessLayer

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Required for flash messages

# Initialize database access layer
dal = DatabaseAccessLayer()

# JavaScript code
JS_CODE = """
// Shared: set current year and highlight active nav
document.addEventListener('DOMContentLoaded', () => {
    const yearEl = document.getElementById('year');
    if (yearEl) yearEl.textContent = new Date().getFullYear();
  
    const path = (location.pathname.split('/').pop() || '').toLowerCase();
    const map = {
      '': 'home',
      'about': 'about',
      'resume': 'resume',
      'projects': 'projects',
      'contact': 'contact',
      'thankyou': 'home'
    };
    const key = map[path] || '';
    document.querySelectorAll(`[data-nav="${key}"]`).forEach(a => a.classList.add('active'));
  
    // Contact form validation and redirect
    const form = document.getElementById('contactForm');
    if (form) {
      form.addEventListener('submit', (e) => {
        e.preventDefault();
        const errs = [];
  
        const firstName = document.getElementById('firstName');
        const lastName = document.getElementById('lastName');
        const email = document.getElementById('email');
        const password = document.getElementById('password');
        const confirmPassword = document.getElementById('confirmPassword');
        const message = document.getElementById('message');
  
        // helper to set error text and aria-invalid
        const setErr = (el, msg) => {
          const msgEl = document.getElementById(`${el.id}-error`);
          el.setAttribute('aria-invalid', msg ? 'true' : 'false');
          if (msgEl) msgEl.textContent = msg || '';
          if (msg) errs.push(el);
        };
  
        // Clear prior errors
        [firstName,lastName,email,password,confirmPassword,message].forEach(el => setErr(el, ''));
  
        if (!firstName.value.trim()) setErr(firstName, 'First name is required.');
        if (!lastName.value.trim()) setErr(lastName, 'Last name is required.');
  
        const emailVal = email.value.trim();
        const emailOk = /^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(emailVal);
        if (!emailVal) setErr(email, 'Email is required.');
        else if (!emailOk) setErr(email, 'Enter a valid email address.');
  
        if (!password.value) setErr(password, 'Password is required.');
        else if (password.value.length < 8) setErr(password, 'Password must be at least 8 characters.');
  
        if (!confirmPassword.value) setErr(confirmPassword, 'Confirm your password.');
        else if (confirmPassword.value !== password.value) setErr(confirmPassword, 'Passwords must match.');

        if (!message.value.trim()) setErr(message, 'Please enter a message.');
  
        if (errs.length) {
          errs[0].focus();
          return;
        }
        // Success: simulate submit and redirect
        location.href = '/thankyou';
      });
    }
    // Header shadow on scroll
    const header = document.querySelector('.site-header');
    if (header) {
      const setShadow = () => header.classList.toggle('scrolled', window.scrollY > 4);
      setShadow();
      window.addEventListener('scroll', setShadow, { passive: true });
    }

    // Auto-expanding textarea
    const textarea = document.getElementById('message');
    if (textarea) {
      const adjustHeight = () => {
        textarea.style.height = 'auto';
        textarea.style.height = textarea.scrollHeight + 'px';
      };
      textarea.addEventListener('input', adjustHeight);
      adjustHeight(); // Initial adjustment
    }

    // Reveal-on-scroll
    const revealEls = Array.from(document.querySelectorAll('.reveal'));
    if (revealEls.length && 'IntersectionObserver' in window) {
      const io = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
          if (entry.isIntersecting) {
            entry.target.classList.add('show');
            io.unobserve(entry.target);
          }
        });
      }, { threshold: 0.15 });
      revealEls.forEach(el => io.observe(el));
    } else {
      // Fallback: show immediately
      revealEls.forEach(el => el.classList.add('show'));
    }

    // Delete confirmation function
    window.confirmDelete = function(projectId, projectTitle) {
      if (confirm(`Are you sure you want to delete "${projectTitle}"? This action cannot be undone.`)) {
        // Create a form and submit it to delete the project
        const form = document.createElement('form');
        form.method = 'POST';
        form.action = `/delete-project/${projectId}`;
        
        // Add CSRF protection token if needed
        const csrfToken = document.createElement('input');
        csrfToken.type = 'hidden';
        csrfToken.name = 'csrf_token';
        csrfToken.value = '{{ csrf_token() }}' || '';
        form.appendChild(csrfToken);
        
        document.body.appendChild(form);
        form.submit();
      }
    };

    // Image upload function for add-project form
    window.uploadImageForForm = function(input) {
      if (input.files && input.files[0]) {
        const file = input.files[0];
        const formData = new FormData();
        formData.append('file', file);
        
        fetch('/upload-image', {
          method: 'POST',
          body: formData
        })
        .then(response => response.json())
        .then(data => {
          if (data.success) {
            // Auto-fill the filename field
            document.getElementById('image_filename').value = data.filename;
            alert(`Image uploaded successfully! Filename: ${data.filename}`);
          } else {
            alert(`Upload failed: ${data.error}`);
          }
        })
        .catch(error => {
          alert(`Upload error: ${error.message}`);
        });
      }
    };

    // Image upload function for individual projects
    window.uploadImageForProject = function(projectId, projectTitle) {
      document.getElementById(`projectFileInput${projectId}`).click();
    };

    // Handle project image upload
    window.handleProjectImageUpload = function(input, projectId, projectTitle) {
      if (input.files && input.files[0]) {
        const file = input.files[0];
        const formData = new FormData();
        formData.append('file', file);
        formData.append('project_id', projectId);
        
        fetch('/upload-project-image', {
          method: 'POST',
          body: formData
        })
        .then(response => response.json())
        .then(data => {
          if (data.success) {
            alert(`Image uploaded successfully for "${projectTitle}"! Filename: ${data.filename}`);
            // Refresh the page to show the new image
            location.reload();
          } else {
            alert(`Upload failed: ${data.error}`);
          }
        })
        .catch(error => {
          alert(`Upload error: ${error.message}`);
        });
      }
    };
  });
"""

# Common navigation template
def get_nav():
    return '''
    <header class="site-header">
      <nav class="nav container" aria-label="Primary">
        <a class="brand" href="/">VN</a>
        <div class="links">
          <a href="/" data-nav="home">Home</a>
          <a href="/about" data-nav="about">About</a>
          <a href="/resume" data-nav="resume">Resume</a>
          <a href="/projects" data-nav="projects">Projects</a>
          <a href="/contact" data-nav="contact">Contact</a>
          <a href="https://github.com/Vaikunth-Narayanan-IU/AIDD_Assignment5_Personal_Website" target="_blank" rel="noopener">GitHub Repo</a>
        </div>
      </nav>
    </header>
    '''

# Common footer template
def get_footer():
    return '''
    <footer class="site-footer">
      <div class="container">© <span id="year"></span> Vaikunth Narayanan</div>
    </footer>
    '''

# Base template
def render_page(title, content, description=""):
    flash_messages = ""
    with app.app_context():
        from flask import get_flashed_messages
        messages = get_flashed_messages(with_categories=True)
        if messages:
            flash_messages = '<div class="flash-messages">'
            for category, message in messages:
                flash_messages += f'<div class="alert alert-{category}">{message}</div>'
            flash_messages += '</div>'
    
    return f'''
    <!doctype html>
    <html lang="en">
    <head>
      <meta charset="utf-8" />
      <meta name="viewport" content="width=device-width, initial-scale=1" />
      <title>{title}</title>
      <meta name="description" content="{description}" />
      <link rel="stylesheet" href="/static/styles.css" />
    </head>
    <body>
      {get_nav()}
      {flash_messages}
      {content}
      {get_footer()}
      <script>{JS_CODE}</script>
    </body>
    </html>
    '''

@app.route('/')
def index():
    content = '''
    <main class="container">
      <section class="hero reveal">
        <img src="/static/images/Srivaikunthan_Headshot.jpg" class="avatar" alt="Professional headshot of Vaikunth Narayanan" />
        <div class="reveal">
        <h1 class="name">Vaikunth Narayanan</h1>
        <p class="tag">MSIS @ Kelley · Analytics, Product, and Engineering</p>
        <div class="cta">
          <a class="btn primary" href="/resume">View Resume</a>
          <a class="btn" href="https://www.linkedin.com/in/srivaikunthan/" target="_blank" rel="noopener">LinkedIn</a>
          <a class="btn" href="https://github.com/Vaikunth-Narayanan-IU" target="_blank" rel="noopener">GitHub</a>
        </div>
      </div>
    </section>

     <section class="cards">
       <article class="card reveal">
        <h2>About</h2>
        <p>Background in Deloitte analytics and product‑minded solution delivery with strengths in Workday reporting, SQL, and data storytelling.</p>
        <a class="btn ghost" href="/about">Learn more</a>
      </article>
       <article class="card reveal">
        <h2>Projects</h2>
        <p>From a Community Circles product case to robust database tooling, selected work spans research, prototyping, and implementation.</p>
        <a class="btn ghost" href="/projects">See projects</a>
      </article>
       <article class="card reveal">
        <h2>Contact</h2>
        <p>Open to product and analytics roles; connect via email, LinkedIn, or the contact form for opportunities and collaborations.</p>
        <a class="btn ghost" href="/contact">Get in touch</a>
      </article>
    </section>
  </main>
    '''
    return render_page("Vaikunth Narayanan — Portfolio", content, "MSIS candidate at Kelley; analytics, product, and engineering focus.")

@app.route('/about')
def about():
    content = '''
    <main class="container">
      <div class="page-header">
        <h1>About</h1>
        <p class="small">A bit more context on my background and interests.</p>
      </div>

      <section class="about-grid reveal">
        <img src="/static/images/Srivaikunthan_Headshot.jpg" alt="Headshot of Vaikunth Narayanan" class="about-photo" />
        <div>
          <p>
            I am an MSIS candidate at the Kelley School of Business with experience across analytics,
            product, and engineering. I enjoy turning ambiguous problems into measurable outcomes, and
            I'm comfortable navigating both technical detail and business impact.
          </p>
          <p>
            Previously at Deloitte, I worked on Workday reporting and dashboarding, collaborating with
            cross-functional teams to improve data quality and streamline processes. I'm passionate about
            building solutions with clear success metrics and strong user empathy.
          </p>
          <p>
            Outside work, I'm into sports, sustainability, and the occasional gaming session. I speak
            French and love connecting with new communities.
          </p>
        </div>
      </section>

      <section class="reveal" aria-labelledby="trajectory-title" style="margin-top:22px">
        <h2 id="trajectory-title">Trajectory</h2>
        <div class="timeline">
          <div class="timeline-path"></div>
          <article class="milestone" style="--i:0">
            <div class="dot"></div>
            <div class="card">
              <h3>MSIS, Kelley School of Business</h3>
              <div class="meta">Jun 2025 — Present</div>
              <p>Deepening in process mining, solution architecture, and data modeling with a product lens.</p>
            </div>
          </article>
          <article class="milestone" style="--i:1">
            <div class="dot"></div>
            <div class="card">
              <h3>Deloitte USI — Analyst</h3>
              <div class="meta">Sep 2023 — May 2025</div>
              <p>Workday reporting, stakeholder alignment, and delivery across SIT/UAT with measurable outcomes.</p>
            </div>
          </article>
          <article class="milestone" style="--i:2">
            <div class="dot"></div>
            <div class="card">
              <h3>Vellore Institute of Technology</h3>
              <div class="meta">Jul 2019 — Aug 2023</div>
              <p>B.Tech in Electronics & Communication Engineering. Foundations in ML and analytics.</p>
            </div>
          </article>
        </div>
      </section>
    </main>
    '''
    return render_page("About — Vaikunth Narayanan", content, "About Vaikunth Narayanan — MSIS candidate with analytics and product experience.")

@app.route('/resume')
def resume():
    content = '''
    <main class="container">
      <div class="page-header">
        <h1>Resume</h1>
        <p class="small">View online or download the PDF version.</p>
        <div class="cta" style="margin-top:12px">
          <a class="btn primary" href="/static/Narayanan-Vaikunth.pdf" download>Download PDF</a>
        </div>
      </div>

      <section class="embed reveal">
        <object data="/static/Narayanan-Vaikunth.pdf" type="application/pdf" aria-label="Resume PDF" width="100%" height="800">
          <p>Your browser can't display PDFs. <a href="/static/Narayanan-Vaikunth.pdf" download>Download the resume</a> instead.</p>
        </object>
      </section>
    </main>
    '''
    return render_page("Resume — Vaikunth Narayanan", content, "Resume of Vaikunth Narayanan — experience, education, and skills.")

@app.route('/projects')
def projects():
    # Get projects from database
    projects_data = dal.get_all_projects()
    
    # Build projects table HTML
    projects_table = '<table class="projects-table">'
    projects_table += '''
    <thead>
        <tr>
            <th>Title</th>
            <th>Description</th>
            <th>Image</th>
            <th>Upload Image</th>
            <th>Actions</th>
        </tr>
    </thead>
    <tbody>
    '''
    
    for project in projects_data:
        image_path = f"/static/images/{project['image_filename']}"
        projects_table += f'''
        <tr class="reveal">
            <td><strong>{project['title']}</strong></td>
            <td>{project['description']}</td>
            <td><img src="{image_path}" alt="{project['title']}" class="project-image" /></td>
            <td>
                <button class="btn upload-btn" onclick="uploadImageForProject({project['id']}, '{project['title']}')" style="background: #10b981; color: white; border: none;">
                    Upload
                </button>
                <input type="file" id="projectFileInput{project['id']}" accept="image/*" style="display: none;" onchange="handleProjectImageUpload(this, {project['id']}, '{project['title']}')">
            </td>
            <td>
                <button class="btn delete-btn" onclick="confirmDelete({project['id']}, '{project['title']}')" style="background: #ef4444; color: white; border: none;">
                    Delete
                </button>
            </td>
        </tr>
        '''
    
    projects_table += '</tbody></table>'
    
    content = f'''
    <main class="container">
      <div class="page-header">
        <h1>Projects</h1>
        <p class="small">A few highlights from recent work and experiments.</p>
        <div class="cta" style="margin-top:12px">
          <a class="btn primary" href="/add-project">Add New Project</a>
        </div>
      </div>

      <section class="projects-section">
        {projects_table}
      </section>
    </main>
    '''
    return render_page("Projects — Vaikunth Narayanan", content, "Selected projects by Vaikunth Narayanan.")

@app.route('/add-project', methods=['GET', 'POST'])
def add_project():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        image_filename = request.form.get('image_filename', '').strip()
        
        if not title or not description or not image_filename:
            flash('All fields are required!', 'error')
        else:
            try:
                dal.add_project(title, description, image_filename)
                flash('Project added successfully!', 'success')
                return redirect(url_for('projects'))
            except Exception as e:
                flash(f'Error adding project: {str(e)}', 'error')
    
    content = '''
    <main class="container">
      <div class="page-header">
        <h1>Add New Project</h1>
        <p class="small">Add a new project to your portfolio.</p>
      </div>

      <section class="reveal">
        <form method="POST" class="form" novalidate>
          <div class="field">
            <label for="title">Project Title</label>
            <input id="title" name="title" required />
          </div>
          <div class="field">
            <label for="description">Description</label>
            <textarea id="description" name="description" rows="4" required></textarea>
          </div>
          <div class="field">
            <label for="image_filename">Image Filename</label>
            <div style="display: flex; gap: 10px; align-items: center;">
              <input id="image_filename" name="image_filename" placeholder="e.g., my_project.svg or my_project.jpg" required style="flex: 1;" />
              <button type="button" class="btn upload-btn" onclick="document.getElementById('formFileInput').click()">Upload</button>
            </div>
            <input type="file" id="formFileInput" accept="image/*" style="display: none;" onchange="uploadImageForForm(this)">
            <small>Note: Either upload an image file or enter the filename manually if you've already uploaded it.</small>
          </div>
          <div class="cta">
            <button class="btn primary" type="submit">Add Project</button>
            <a class="btn" href="/projects">Cancel</a>
          </div>
        </form>
      </section>
    </main>
    '''
    return render_page("Add Project — Vaikunth Narayanan", content, "Add a new project to your portfolio.")

@app.route('/delete-project/<int:project_id>', methods=['POST'])
def delete_project(project_id):
    try:
        # Get project details for flash message
        project = dal.get_project_by_id(project_id)
        if not project:
            flash('Project not found!', 'error')
            return redirect(url_for('projects'))
        
        # Delete the project
        success = dal.delete_project(project_id)
        if success:
            flash(f'Project "{project["title"]}" deleted successfully!', 'success')
        else:
            flash('Failed to delete project!', 'error')
    except Exception as e:
        flash(f'Error deleting project: {str(e)}', 'error')
    
    return redirect(url_for('projects'))

@app.route('/upload-image', methods=['POST'])
def upload_image():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file provided'})
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'})
        
        if file:
            # Generate a unique filename to avoid conflicts
            filename = secure_filename(file.filename)
            name, ext = os.path.splitext(filename)
            unique_filename = f"{name}_{uuid.uuid4().hex[:8]}{ext}"
            
            # Ensure the upload directory exists
            upload_dir = os.path.join(os.path.dirname(__file__), 'static', 'images')
            os.makedirs(upload_dir, exist_ok=True)
            
            # Save the file
            file_path = os.path.join(upload_dir, unique_filename)
            file.save(file_path)
            
            return jsonify({'success': True, 'filename': unique_filename})
        else:
            return jsonify({'success': False, 'error': 'Invalid file'})
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/upload-project-image', methods=['POST'])
def upload_project_image():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file provided'})
        
        project_id = request.form.get('project_id')
        if not project_id:
            return jsonify({'success': False, 'error': 'No project ID provided'})
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'})
        
        if file:
            # Generate a unique filename to avoid conflicts
            filename = secure_filename(file.filename)
            name, ext = os.path.splitext(filename)
            unique_filename = f"{name}_{uuid.uuid4().hex[:8]}{ext}"
            
            # Ensure the upload directory exists
            upload_dir = os.path.join(os.path.dirname(__file__), 'static', 'images')
            os.makedirs(upload_dir, exist_ok=True)
            
            # Save the file
            file_path = os.path.join(upload_dir, unique_filename)
            file.save(file_path)
            
            # Update the project's image filename in the database
            success = dal.update_project_image(project_id, unique_filename)
            if success:
                return jsonify({'success': True, 'filename': unique_filename})
            else:
                # If database update fails, delete the uploaded file
                if os.path.exists(file_path):
                    os.remove(file_path)
                return jsonify({'success': False, 'error': 'Failed to update project in database'})
        else:
            return jsonify({'success': False, 'error': 'Invalid file'})
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/contact')
def contact():
    content = '''
    <main class="container">
      <div class="page-header">
        <h1>Contact</h1>
        <p class="small">Prefer email or LinkedIn? Use the form or the links below.</p>
      </div>

      <section class="reveal">
        <form id="contactForm" class="form" novalidate>
          <div class="field">
            <label for="firstName">First Name</label>
            <input id="firstName" name="firstName" autocomplete="given-name" />
            <div id="firstName-error" class="error" aria-live="polite"></div>
          </div>
          <div class="field">
            <label for="lastName">Last Name</label>
            <input id="lastName" name="lastName" autocomplete="family-name" />
            <div id="lastName-error" class="error" aria-live="polite"></div>
          </div>
          <div class="field">
            <label for="email">Email</label>
            <input id="email" name="email" type="email" autocomplete="email" />
            <div id="email-error" class="error" aria-live="polite"></div>
          </div>
          <div class="field">
            <label for="password">Password</label>
            <input id="password" name="password" type="password" autocomplete="new-password" />
            <div id="password-error" class="error" aria-live="polite"></div>
          </div>
          <div class="field">
            <label for="confirmPassword">Confirm Password</label>
            <input id="confirmPassword" name="confirmPassword" type="password" autocomplete="new-password" />
            <div id="confirmPassword-error" class="error" aria-live="polite"></div>
          </div>
          <div class="field">
            <label for="message">Message</label>
            <textarea id="message" name="message" rows="5" placeholder="How can I help?"></textarea>
            <div id="message-error" class="error" aria-live="polite"></div>
          </div>
          <button class="btn primary" type="submit">Submit</button>
        </form>
        <p style="margin-top:16px">
          Or reach out directly: <a href="mailto:nsr@iu.edu">nsr@iu.edu</a> ·
          <a href="https://www.linkedin.com/in/srivaikunthan/" target="_blank" rel="noopener">LinkedIn</a>
        </p>
      </section>
    </main>
    '''
    return render_page("Contact — Vaikunth Narayanan", content, "Contact Vaikunth Narayanan.")

@app.route('/thankyou')
def thankyou():
    content = '''
    <main class="container center">
      <div class="reveal">
        <h1>Thank you!</h1>
        <p class="small">Your message has been received. I'll get back to you soon.</p>
        <p><a class="btn" href="/">Return home</a></p>
      </div>
    </main>
    '''
    return render_page("Thank You — Vaikunth Narayanan", content, "Thank you for your message.")

# Static file routes
@app.route('/static/<path:filename>')
def static_files(filename):
    return send_file(os.path.join(os.path.dirname(__file__), filename))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

