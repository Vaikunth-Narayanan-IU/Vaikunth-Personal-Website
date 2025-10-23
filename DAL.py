import sqlite3
import os
from typing import List, Dict, Optional

class DatabaseAccessLayer:
    def __init__(self, db_path: str = "projects.db"):
        """Initialize the database access layer with the database path."""
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database and create tables if they don't exist."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create projects table if it doesn't exist
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                image_filename TEXT NOT NULL,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Insert sample data if table is empty
        cursor.execute('SELECT COUNT(*) FROM projects')
        if cursor.fetchone()[0] == 0:
            self._insert_sample_data(cursor)
        
        conn.commit()
        conn.close()
    
    def _insert_sample_data(self, cursor):
        """Insert sample project data."""
        sample_projects = [
            (
                "Instagram \"Community Circles\" — Product Case",
                "Defined success metrics and prototyped a community discovery feature to drive engagement.",
                "community_circles.svg"
            ),
            (
                "Employee Database Toolkit",
                "SQL schema creation and CRUD routines for a reproducible employee database workflow.",
                "database_toolkit.svg"
            ),
            (
                "Dual-Stage Fatigue & Distraction Detection",
                "Ensemble of ResNet‑50 with custom CNN and CBAM attention for driver monitoring.",
                "fatigue_detection.svg"
            )
        ]
        
        cursor.executemany('''
            INSERT INTO projects (title, description, image_filename)
            VALUES (?, ?, ?)
        ''', sample_projects)
    
    def get_connection(self):
        """Get a database connection."""
        return sqlite3.connect(self.db_path)
    
    def get_all_projects(self) -> List[Dict]:
        """Retrieve all projects from the database."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, title, description, image_filename, created_date, updated_date
            FROM projects
            ORDER BY created_date DESC
        ''')
        
        columns = [description[0] for description in cursor.description]
        projects = [dict(zip(columns, row)) for row in cursor.fetchall()]
        
        conn.close()
        return projects
    
    def get_project_by_id(self, project_id: int) -> Optional[Dict]:
        """Retrieve a specific project by ID."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, title, description, image_filename, created_date, updated_date
            FROM projects
            WHERE id = ?
        ''', (project_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            columns = ['id', 'title', 'description', 'image_filename', 'created_date', 'updated_date']
            return dict(zip(columns, row))
        return None
    
    def add_project(self, title: str, description: str, image_filename: str) -> int:
        """Add a new project to the database."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO projects (title, description, image_filename)
            VALUES (?, ?, ?)
        ''', (title, description, image_filename))
        
        project_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return project_id
    
    def update_project(self, project_id: int, title: str, description: str, image_filename: str) -> bool:
        """Update an existing project."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE projects
            SET title = ?, description = ?, image_filename = ?, updated_date = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (title, description, image_filename, project_id))
        
        rows_affected = cursor.rowcount
        conn.commit()
        conn.close()
        
        return rows_affected > 0
    
    def delete_project(self, project_id: int) -> bool:
        """Delete a project from the database."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM projects WHERE id = ?', (project_id,))
        
        rows_affected = cursor.rowcount
        conn.commit()
        conn.close()
        
        return rows_affected > 0
    
    def update_project_image(self, project_id: int, image_filename: str) -> bool:
        """Update only the image filename for a project."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE projects
            SET image_filename = ?, updated_date = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (image_filename, project_id))
        
        rows_affected = cursor.rowcount
        conn.commit()
        conn.close()
        
        return rows_affected > 0
    
    def close(self):
        """Close any open connections (for cleanup)."""
        pass  # SQLite connections are closed after each operation
