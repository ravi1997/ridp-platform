import pytest
from app.app import app as flask_app

@pytest.fixture
def app():
    """Create and configure a new app instance for each test."""
    # Setup test config
    flask_app.config.update({
        "TESTING": True,
    })
    yield flask_app
    # Clean up / reset resources here

@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()

@pytest.fixture
def runner(app):
    """A test runner for the app's Click commands."""
    return app.test_cli_runner()
