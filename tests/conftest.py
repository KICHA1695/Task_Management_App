"""
Pytest Fixtures and Test Configuration
Defines reusable test fixtures for HTTP client and authenticated user sessions.
"""
import uuid
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def client():
    """
    Provides a shared FastAPI TestClient instance for making API calls.
    """
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def user_a(client):
    """
    Registers and logs in User A (Alice), returning credentials and auth header.
    """
    suffix = uuid.uuid4().hex[:6]
    username = f"alice_{suffix}"
    email = f"alice_{suffix}@example.com"
    password = "StrongPassword123!"

    # Register
    client.post(
        "/auth/register",
        json={"username": username, "email": email, "password": password},
    )

    # Login to get JWT
    res = client.post("/auth/login", data={"username": username, "password": password})
    token = res.json()["access_token"]

    return {
        "username": username,
        "email": email,
        "password": password,
        "token": token,
        "headers": {"Authorization": f"Bearer {token}"},
    }


@pytest.fixture
def user_b(client):
    """
    Registers and logs in User B (Bob), returning credentials and auth header.
    """
    suffix = uuid.uuid4().hex[:6]
    username = f"bob_{suffix}"
    email = f"bob_{suffix}@example.com"
    password = "StrongPassword123!"

    # Register
    client.post(
        "/auth/register",
        json={"username": username, "email": email, "password": password},
    )

    # Login to get JWT
    res = client.post("/auth/login", data={"username": username, "password": password})
    token = res.json()["access_token"]

    return {
        "username": username,
        "email": email,
        "password": password,
        "token": token,
        "headers": {"Authorization": f"Bearer {token}"},
    }
