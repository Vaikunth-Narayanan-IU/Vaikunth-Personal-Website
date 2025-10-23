# Vaikunth Narayanan - Personal Portfolio Website

A modern, responsive personal portfolio website built with Flask, featuring project management, image uploads, and Docker containerization.

## 🚀 Features

- **Responsive Design**: Modern, dark-themed UI with smooth animations
- **Project Management**: Add, view, and delete projects with descriptions
- **Image Upload**: Upload images for projects directly through the web interface
- **Interactive Contact Form**: Client-side validation with smooth UX
- **Docker Support**: Fully containerized application
- **Database Integration**: SQLite database for project storage
- **Professional Resume**: Embedded PDF viewer

## 🛠️ Tech Stack

- **Backend**: Flask (Python)
- **Frontend**: HTML5, CSS3, JavaScript
- **Database**: SQLite
- **Styling**: Custom CSS with modern design patterns
- **Containerization**: Docker & Docker Compose
- **Deployment**: GitHub Codespaces ready

## 📁 Project Structure

```
flask_portfolio_assignment/
├── app.py                 # Main Flask application
├── DAL.py                # Database Access Layer
├── requirements.txt      # Python dependencies
├── Dockerfile           # Docker configuration
├── docker-compose.yml   # Docker Compose setup
├── static/
│   ├── styles.css       # Custom CSS styles
│   ├── images/          # Project images and assets
│   └── Narayanan-Vaikunth.pdf  # Resume
├── projects.db          # SQLite database
└── README.md           # This file
```

## 🚀 Quick Start

### Option 1: Local Development

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd flask_portfolio_assignment
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Access the website**
   Open http://localhost:5000 in your browser

### Option 2: Docker

1. **Build and run with Docker Compose**
   ```bash
   docker-compose up -d
   ```

2. **Or build and run manually**
   ```bash
   docker build -t vaikunth-portfolio .
   docker run -d -p 5000:5000 vaikunth-portfolio
   ```

3. **Access the website**
   Open http://localhost:5000 in your browser

### Option 3: GitHub Codespaces

1. **Open in Codespaces**
   - Click "Code" → "Codespaces" → "Create codespace on main"
   - Wait for the environment to load

2. **Run the application**
   ```bash
   python app.py
   ```

3. **Access the website**
   - Click "Ports" tab in Codespaces
   - Click "Open in Browser" for port 5000

## 🎯 Key Features Explained

### Project Management
- **Add Projects**: Use the "Add New Project" button to create new entries
- **Upload Images**: Each project can have custom images uploaded directly
- **Delete Projects**: Remove projects with confirmation dialog
- **Responsive Table**: Clean, organized display of all projects

### Image Upload System
- **Multiple Upload Options**: Upload from projects page or add-project form
- **File Type Support**: Supports JPG, PNG, SVG, and other image formats
- **Unique Naming**: Automatic filename generation to prevent conflicts
- **Database Integration**: Images are linked to specific projects

### Modern UI/UX
- **Dark Theme**: Professional dark color scheme
- **Smooth Animations**: CSS transitions and hover effects
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Accessibility**: Proper ARIA labels and keyboard navigation

## 🔧 Configuration

### Environment Variables
- `FLASK_ENV`: Set to 'development' for debug mode
- `FLASK_DEBUG`: Enable/disable debug mode

### Database
- SQLite database (`projects.db`) stores all project information
- Automatic database initialization with sample data
- Database schema includes: id, title, description, image_filename, timestamps

## 📸 Screenshots

The website includes:
- Professional homepage with hero section
- About page with timeline
- Interactive projects table
- Resume viewer
- Contact form with validation

## 🚀 Deployment

### GitHub Codespaces
This repository is optimized for GitHub Codespaces:
- Automatic environment setup
- Port forwarding configured
- Ready-to-run configuration

### Docker Deployment
- Production-ready Dockerfile
- Docker Compose for easy management
- Optimized for cloud deployment

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is for educational and portfolio purposes.

## 👨‍💻 Author

**Vaikunth Narayanan**
- MSIS Candidate @ Kelley School of Business
- LinkedIn: [srivaikunthan](https://www.linkedin.com/in/srivaikunthan/)
- GitHub: [Vaikunth-Narayanan-IU](https://github.com/Vaikunth-Narayanan-IU)
- Email: nsr@iu.edu

---

*Built with ❤️ using Flask, Docker, and modern web technologies*