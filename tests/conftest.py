import sys
import os

# Add the project root directory (bugtracker) to the Python path
# os.path.dirname(__file__) is the 'tests' directory
# os.path.join(..., '..') goes one level up to the root
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
from app import create_app
from app.extensions import db


@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()
