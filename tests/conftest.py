import pytest
import os
import sys

# Ensure devvault directory is in python sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from database.connection import init_db, get_db


@pytest.fixture(scope="session")
def app():
    """Create Flask test application configured with an in-memory mock MongoDB."""
    # Force mock database so tests never touch production/local mongo or fail if mongo is offline
    init_db(force_mock=True)
    test_app = create_app(config_name="testing")
    return test_app


@pytest.fixture(autouse=True)
def clean_db():
    """Wipe all collections before each test for clean isolation."""
    db = get_db()
    db.projects.delete_many({})
    db.members.delete_many({})
    db.tasks.delete_many({})
    yield
    db.projects.delete_many({})
    db.members.delete_many({})
    db.tasks.delete_many({})


@pytest.fixture
def client(app):
    """Flask test client."""
    return app.test_client()
