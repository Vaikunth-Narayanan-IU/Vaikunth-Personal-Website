"""
Test suite for database operations in the Flask portfolio application.
Tests the DatabaseAccessLayer (DAL) class functionality.
"""

import pytest
import tempfile
import os
from DAL import DatabaseAccessLayer


class TestDatabaseAccessLayer:
    """Test cases for DatabaseAccessLayer class."""
    
    @pytest.fixture
    def test_dal(self):
        """Create a test database access layer with temporary database."""
        db_fd, db_path = tempfile.mkstemp(suffix='.db')
        test_dal = DatabaseAccessLayer(db_path)
        test_dal.init_database()
        
        yield test_dal
        
        os.close(db_fd)
        os.unlink(db_path)
    
    def test_database_initialization(self, test_dal):
        """Test that database initializes correctly with sample data."""
        projects = test_dal.get_all_projects()
        
        # Should have sample projects
        assert len(projects) >= 3
        
        # Check sample project structure
        sample_project = projects[0]
        assert 'id' in sample_project
        assert 'title' in sample_project
        assert 'description' in sample_project
        assert 'image_filename' in sample_project
        assert 'created_date' in sample_project
        assert 'updated_date' in sample_project
    
    def test_add_project(self, test_dal):
        """Test adding a new project to the database."""
        initial_count = len(test_dal.get_all_projects())
        
        project_id = test_dal.add_project(
            title="Test Project",
            description="This is a test project",
            image_filename="test.jpg"
        )
        
        assert project_id is not None
        assert project_id > 0
        
        # Verify project was added
        projects = test_dal.get_all_projects()
        assert len(projects) == initial_count + 1
        
        # Find the added project
        added_project = None
        for project in projects:
            if project['id'] == project_id:
                added_project = project
                break
        
        assert added_project is not None
        assert added_project['title'] == "Test Project"
        assert added_project['description'] == "This is a test project"
        assert added_project['image_filename'] == "test.jpg"
    
    def test_get_project_by_id(self, test_dal):
        """Test retrieving a specific project by ID."""
        # Add a test project
        project_id = test_dal.add_project(
            title="Specific Project",
            description="Project for ID testing",
            image_filename="specific.jpg"
        )
        
        # Retrieve the project
        project = test_dal.get_project_by_id(project_id)
        
        assert project is not None
        assert project['id'] == project_id
        assert project['title'] == "Specific Project"
        assert project['description'] == "Project for ID testing"
        assert project['image_filename'] == "specific.jpg"
    
    def test_get_project_by_nonexistent_id(self, test_dal):
        """Test retrieving a project with non-existent ID."""
        project = test_dal.get_project_by_id(99999)
        assert project is None
    
    def test_update_project(self, test_dal):
        """Test updating an existing project."""
        # Add a test project
        project_id = test_dal.add_project(
            title="Original Title",
            description="Original description",
            image_filename="original.jpg"
        )
        
        # Update the project
        success = test_dal.update_project(
            project_id=project_id,
            title="Updated Title",
            description="Updated description",
            image_filename="updated.jpg"
        )
        
        assert success is True
        
        # Verify the update
        updated_project = test_dal.get_project_by_id(project_id)
        assert updated_project['title'] == "Updated Title"
        assert updated_project['description'] == "Updated description"
        assert updated_project['image_filename'] == "updated.jpg"
    
    def test_update_project_image_only(self, test_dal):
        """Test updating only the image filename of a project."""
        # Add a test project
        project_id = test_dal.add_project(
            title="Image Test Project",
            description="Testing image update",
            image_filename="original.jpg"
        )
        
        # Update only the image
        success = test_dal.update_project_image(project_id, "new_image.jpg")
        
        assert success is True
        
        # Verify the update
        updated_project = test_dal.get_project_by_id(project_id)
        assert updated_project['title'] == "Image Test Project"  # Should remain unchanged
        assert updated_project['description'] == "Testing image update"  # Should remain unchanged
        assert updated_project['image_filename'] == "new_image.jpg"  # Should be updated
    
    def test_delete_project(self, test_dal):
        """Test deleting a project from the database."""
        # Add a test project
        project_id = test_dal.add_project(
            title="To Be Deleted",
            description="This project will be deleted",
            image_filename="delete.jpg"
        )
        
        initial_count = len(test_dal.get_all_projects())
        
        # Delete the project
        success = test_dal.delete_project(project_id)
        
        assert success is True
        
        # Verify project was deleted
        projects = test_dal.get_all_projects()
        assert len(projects) == initial_count - 1
        
        # Verify project no longer exists
        deleted_project = test_dal.get_project_by_id(project_id)
        assert deleted_project is None
    
    def test_delete_nonexistent_project(self, test_dal):
        """Test deleting a project that doesn't exist."""
        success = test_dal.delete_project(99999)
        assert success is False
    
    def test_get_all_projects_order(self, test_dal):
        """Test that projects are returned in correct order (newest first)."""
        # Add multiple projects with small delays to ensure different timestamps
        import time
        
        project1_id = test_dal.add_project("Project 1", "First project", "img1.jpg")
        time.sleep(0.1)
        project2_id = test_dal.add_project("Project 2", "Second project", "img2.jpg")
        time.sleep(0.1)
        project3_id = test_dal.add_project("Project 3", "Third project", "img3.jpg")
        
        projects = test_dal.get_all_projects()
        
        # Find our test projects in the results
        test_projects = [p for p in projects if p['id'] in [project1_id, project2_id, project3_id]]
        
        # Should have exactly 3 test projects
        assert len(test_projects) == 3
        
        # Verify that the projects are ordered by created_date DESC
        # Check that created_date is in descending order
        created_dates = [p['created_date'] for p in test_projects]
        
        # Should be in descending order (newest first)
        assert created_dates[0] >= created_dates[1] >= created_dates[2]
    
    def test_project_timestamps(self, test_dal):
        """Test that created_date and updated_date are properly set."""
        import time
        
        project_id = test_dal.add_project(
            title="Timestamp Test",
            description="Testing timestamps",
            image_filename="timestamp.jpg"
        )
        
        project = test_dal.get_project_by_id(project_id)
        
        assert project['created_date'] is not None
        assert project['updated_date'] is not None
        assert project['created_date'] == project['updated_date']  # Should be equal initially
        
        # Add a longer delay to ensure timestamp difference (SQLite precision is seconds)
        time.sleep(1)
        
        # Update the project
        test_dal.update_project(project_id, "Updated Title", "Updated description", "updated.jpg")
        
        updated_project = test_dal.get_project_by_id(project_id)
        
        # updated_date should be different from created_date after update
        assert updated_project['updated_date'] != updated_project['created_date']
