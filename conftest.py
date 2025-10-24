import pytest
import os
import tempfile
import json
from app import app, dal
from DAL import DatabaseAccessLayer

@pytest.fixture
def client():
    """Create a test client for the Flask application."""
    # Create a temporary database for testing
    db_fd, app.config['DATABASE'] = tempfile.mkstemp()
    app.config['TESTING'] = True
    
    with app.test_client() as client:
        with app.app_context():
            # Initialize test database
            dal.init_database()
        yield client
    
    os.close(db_fd)
    os.unlink(app.config['DATABASE'])

@pytest.fixture
def test_dal():
    """Create a test database access layer."""
    # Create temporary database file
    db_fd, db_path = tempfile.mkstemp(suffix='.db')
    test_dal = DatabaseAccessLayer(db_path)
    test_dal.init_database()
    
    yield test_dal
    
    os.close(db_fd)
    os.unlink(db_path)
