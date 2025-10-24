"""
Test suite for Flask application endpoints.
Tests all routes and functionality of the portfolio website.
"""

import pytest
import json
import tempfile
import os
from app import app, dal
from DAL import DatabaseAccessLayer


class TestFlaskApp:
    """Test cases for Flask application routes and functionality."""
    
    @pytest.fixture
    def client(self):
        """Create a test client for the Flask application."""
        # Create a temporary database for testing
        db_fd, db_path = tempfile.mkstemp(suffix='.db')
        
        # Create a test app instance
        test_app = app
        test_app.config['TESTING'] = True
        
        # Replace the DAL with a test instance
        test_dal = DatabaseAccessLayer(db_path)
        test_dal.init_database()
        
        # Monkey patch the DAL in the app
        test_app.dal = test_dal
        
        with test_app.test_client() as client:
            yield client
        
        os.close(db_fd)
        os.unlink(db_path)
    
    def test_home_page(self, client):
        """Test the home page loads correctly."""
        response = client.get('/')
        
        assert response.status_code == 200
        assert b'Vaikunth Narayanan' in response.data
        assert b'MSIS @ Kelley' in response.data
        assert b'Portfolio' in response.data
    
    def test_about_page(self, client):
        """Test the about page loads correctly."""
        response = client.get('/about')
        
        assert response.status_code == 200
        assert b'About' in response.data
        assert b'MSIS candidate' in response.data
        assert b'Deloitte' in response.data
    
    def test_resume_page(self, client):
        """Test the resume page loads correctly."""
        response = client.get('/resume')
        
        assert response.status_code == 200
        assert b'Resume' in response.data
        assert b'Download PDF' in response.data
        assert b'Narayanan-Vaikunth.pdf' in response.data
    
    def test_projects_page(self, client):
        """Test the projects page loads correctly."""
        response = client.get('/projects')
        
        assert response.status_code == 200
        assert b'Projects' in response.data
        assert b'Add New Project' in response.data
        assert b'projects-table' in response.data
    
    def test_contact_page(self, client):
        """Test the contact page loads correctly."""
        response = client.get('/contact')
        
        assert response.status_code == 200
        assert b'Contact' in response.data
        assert b'contactForm' in response.data
        assert b'firstName' in response.data
        assert b'email' in response.data
    
    def test_thankyou_page(self, client):
        """Test the thank you page loads correctly."""
        response = client.get('/thankyou')
        
        assert response.status_code == 200
        assert b'Thank you!' in response.data
        assert b'Return home' in response.data
    
    def test_add_project_get(self, client):
        """Test the add project page loads correctly."""
        response = client.get('/add-project')
        
        assert response.status_code == 200
        assert b'Add New Project' in response.data
        assert b'Project Title' in response.data
        assert b'Description' in response.data
        assert b'Image Filename' in response.data
    
    def test_add_project_post_success(self, client):
        """Test adding a project successfully."""
        response = client.post('/add-project', data={
            'title': 'Test Project',
            'description': 'This is a test project',
            'image_filename': 'test.jpg'
        }, follow_redirects=True)
        
        assert response.status_code == 200
        assert b'Project added successfully!' in response.data
        assert b'Test Project' in response.data
    
    def test_add_project_post_missing_fields(self, client):
        """Test adding a project with missing fields."""
        response = client.post('/add-project', data={
            'title': 'Test Project',
            'description': '',  # Missing description
            'image_filename': 'test.jpg'
        })
        
        assert response.status_code == 200
        assert b'All fields are required!' in response.data
    
    def test_delete_project_success(self, client):
        """Test deleting a project successfully."""
        # First add a project
        client.post('/add-project', data={
            'title': 'Project to Delete',
            'description': 'This project will be deleted',
            'image_filename': 'delete.jpg'
        })
        
        # Get the project ID (assuming it's the first project)
        projects = client.get('/projects')
        assert b'Project to Delete' in projects.data
        
        # Delete the project (we'll need to extract the project ID from the response)
        # For this test, we'll assume project ID 1 exists
        response = client.post('/delete-project/1', follow_redirects=True)
        
        # The response should redirect to projects page
        assert response.status_code == 200
    
    def test_delete_nonexistent_project(self, client):
        """Test deleting a project that doesn't exist."""
        response = client.post('/delete-project/99999', follow_redirects=True)
        
        assert response.status_code == 200
        assert b'Project not found!' in response.data
    
    def test_upload_image_success(self, client):
        """Test uploading an image successfully."""
        # Create a test image file
        test_image_data = b'fake image data'
        
        response = client.post('/upload-image', data={
            'file': (io.BytesIO(test_image_data), 'test.jpg')
        })
        
        assert response.status_code == 200
        response_data = json.loads(response.data)
        assert response_data['success'] is True
        assert 'filename' in response_data
    
    def test_upload_image_no_file(self, client):
        """Test uploading without a file."""
        response = client.post('/upload-image')
        
        assert response.status_code == 200
        response_data = json.loads(response.data)
        assert response_data['success'] is False
        assert 'No file provided' in response_data['error']
    
    def test_upload_project_image_success(self, client):
        """Test uploading an image for a specific project."""
        # First add a project
        client.post('/add-project', data={
            'title': 'Project for Image Upload',
            'description': 'Testing image upload',
            'image_filename': 'original.jpg'
        })
        
        # Create a test image file
        test_image_data = b'fake image data'
        
        response = client.post('/upload-project-image', data={
            'file': (io.BytesIO(test_image_data), 'new_image.jpg'),
            'project_id': '1'
        })
        
        assert response.status_code == 200
        response_data = json.loads(response.data)
        assert response_data['success'] is True
        assert 'filename' in response_data
    
    def test_upload_project_image_no_project_id(self, client):
        """Test uploading project image without project ID."""
        test_image_data = b'fake image data'
        
        response = client.post('/upload-project-image', data={
            'file': (io.BytesIO(test_image_data), 'test.jpg')
        })
        
        assert response.status_code == 200
        response_data = json.loads(response.data)
        assert response_data['success'] is False
        assert 'No project ID provided' in response_data['error']
    
    def test_static_files(self, client):
        """Test that static files are served correctly."""
        response = client.get('/static/styles.css')
        
        assert response.status_code == 200
        assert b'css' in response.data.lower() or b'style' in response.data.lower()
    
    def test_nonexistent_route(self, client):
        """Test that non-existent routes return 404."""
        response = client.get('/nonexistent-route')
        
        assert response.status_code == 404
    
    def test_projects_table_structure(self, client):
        """Test that the projects table has the correct structure."""
        response = client.get('/projects')
        
        assert response.status_code == 200
        # Check for table headers
        assert b'Title' in response.data
        assert b'Description' in response.data
        assert b'Image' in response.data
        assert b'Upload Image' in response.data
        assert b'Actions' in response.data
    
    def test_projects_table_has_sample_data(self, client):
        """Test that the projects table displays sample data."""
        response = client.get('/projects')
        
        assert response.status_code == 200
        # Check for sample project titles
        assert b'Community Circles' in response.data
        assert b'Database Toolkit' in response.data
        assert b'Fatigue Detection' in response.data
    
    def test_contact_form_validation(self, client):
        """Test that the contact form has proper validation attributes."""
        response = client.get('/contact')
        
        assert response.status_code == 200
        # Check for form validation attributes
        assert b'required' in response.data
        assert b'email' in response.data
        assert b'aria-invalid' in response.data
        assert b'aria-live' in response.data


# Import io for BytesIO
import io
