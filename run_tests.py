#!/usr/bin/env python3
"""
Test runner script for the Flask portfolio application.
Run this script to execute all tests.
"""

import subprocess
import sys
import os

def run_tests():
    """Run all tests using pytest."""
    print("🧪 Running Flask Portfolio Tests...")
    print("=" * 50)
    
    # Change to the project directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    try:
        # Run pytest with coverage
        result = subprocess.run([
            'python', '-m', 'pytest', 
            'tests/', 
            '-v', 
            '--cov=app', 
            '--cov=DAL',
            '--cov-report=term-missing',
            '--cov-report=html:htmlcov'
        ], check=True)
        
        print("\n✅ All tests passed!")
        print("📊 Coverage report generated in htmlcov/")
        
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Tests failed with exit code {e.returncode}")
        sys.exit(1)
    except FileNotFoundError:
        print("❌ pytest not found. Please install it with: pip install pytest pytest-cov")
        sys.exit(1)

if __name__ == "__main__":
    run_tests()
