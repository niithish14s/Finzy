# test setup and fixtures

import os
import sys
import pytest

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture
def app(tmp_path):
    # Set test environment variables
    os.environ["SECRET_KEY"] = "test-secret-key"
    os.environ["GROQ_API_KEY"] = "test-api-key"

    from app import app

    # Use tmp_path (pytest managed) for database
    db_path = str(tmp_path / "test.db")
    app.config["TESTING"] = True
    app.config["WTF_CSRF_ENABLED"] = False

    # Override DB_NAME in database module
    import database
    original_db = database.DB_NAME
    database.DB_NAME = db_path
    database.init_db()

    yield app

    # Cleanup — restore original DB name
    database.DB_NAME = original_db


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def auth_client(client):
    # First, sign up a test user
    client.post("/sign-up", data={
        "username": "testuser",
        "email": "test@example.com",
        "password": "Test@1234",
        "confirm_password": "Test@1234"
    })

    # Then log in
    client.post("/log-in", data={
        "username": "testuser",
        "password": "Test@1234"
    })

    return client
