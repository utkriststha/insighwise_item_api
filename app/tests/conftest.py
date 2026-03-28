"""
Shared test fixtures.

Key design:
- Uses an in-memory SQLite DB per test session (not the real DB).
- Overrides FastAPI's get_db dependency so tests use the test DB.
- auth_headers provides a valid Bearer token for authenticated routes.
- geo_mock patches the external postcode API call so tests don't need internet.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from unittest.mock import patch

from app.main import app
from app.core.database import Base, get_db

TEST_DB_URL = "sqlite:///:memory:"

engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session", autouse=True)
def create_tables():
    """Create all tables once for the test session."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db():
    """Fresh DB session per test, rolled back after each test to isolate state."""
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSession(bind=connection)
    yield session
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture()
def client(db):
    """TestClient with the DB dependency overridden to use the test DB."""
    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def auth_headers():
    """Valid bearer token headers."""
    return {"Authorization": "Bearer test-token-123"}


@pytest.fixture()
def geo_mock():
    """Mock the external postcode API to avoid network calls in tests."""
    mock_data = {
        "latitude": 34.05,
        "longitude": -118.24,
        "direction_from_new_york": "SW",
    }
    with patch("app.services.item.fetch_geo_data", return_value=mock_data) as m:
        yield m


@pytest.fixture()
def valid_item_payload():
    """A valid camelCase item payload matching schema requirements."""
    from datetime import date, timedelta
    future_date = (date.today() + timedelta(weeks=2)).isoformat()
    return {
        "name": "Alice",
        "postcode": "90001",
        "title": "Test Item",
        "users": ["Alice", "Bob"],
        "startDate": future_date,
    }
