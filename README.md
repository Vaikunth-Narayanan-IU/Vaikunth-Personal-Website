# Vaikunth Narayanan - Flask Portfolio

A Flask-based personal portfolio website showcasing experience, projects, and contact information.

## Structure

- `app.py` - Main Flask application with all routes
- `static/styles.css` - All CSS styling
- `static/images/` - Image assets
- `static/Narayanan-Vaikunth.pdf` - Resume PDF

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python app.py
```

3. Open your browser to `http://localhost:5000`

## Features

- **Home Page**: Hero section with avatar, bio, and navigation cards
- **About Page**: Detailed background with animated trajectory timeline
- **Resume Page**: Embedded PDF viewer with download option
- **Projects Page**: Showcase of selected work and experiments
- **Contact Page**: Form validation with auto-expanding textarea
- **Thank You Page**: Confirmation after form submission

## Routes

- `/` - Home page
- `/about` - About page with trajectory
- `/resume` - Resume with PDF embed
- `/projects` - Projects showcase
- `/contact` - Contact form
- `/thankyou` - Thank you confirmation

All pages include responsive navigation and consistent styling.

