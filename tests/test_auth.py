"""
Authentication & Authorization Integration Tests
Uses pytest and FastAPI TestClient to test user lifecycle and JWT security.
"""
import uuid


def test_register_user_success(client):
    """Test successful user registration returns 201 Created and omits password."""
    suffix = uuid.uuid4().hex[:6]
    payload = {
        "username": f"user_{suffix}",
        "email": f"user_{suffix}@example.com",
        "password": "ValidPassword123!",
    }
    res = client.post("/auth/register", json=payload)
    assert res.status_code == 201
    data = res.json()
    assert data["username"] == payload["username"]
    assert data["email"] == payload["email"]
    assert "id" in data
    assert "hashed_password" not in data


def test_register_duplicate_email(client, user_a):
    """Test registering with an existing email returns 400 Bad Request."""
    payload = {
        "username": f"unique_{uuid.uuid4().hex[:6]}",
        "email": user_a["email"],  # already used
        "password": "AnotherPassword123!",
    }
    res = client.post("/auth/register", json=payload)
    assert res.status_code == 400
    assert "Email is already registered" in res.json()["detail"]


def test_register_duplicate_username(client, user_a):
    """Test registering with an existing username returns 400 Bad Request."""
    payload = {
        "username": user_a["username"],  # already used
        "email": f"diff_{uuid.uuid4().hex[:6]}@example.com",
        "password": "AnotherPassword123!",
    }
    res = client.post("/auth/register", json=payload)
    assert res.status_code == 400
    assert "Username is already taken" in res.json()["detail"]


def test_register_invalid_email_format(client):
    """Test registering with an invalid email returns 422 Unprocessable Entity."""
    payload = {
        "username": f"user_{uuid.uuid4().hex[:6]}",
        "email": "not-an-email-address",
        "password": "ValidPassword123!",
    }
    res = client.post("/auth/register", json=payload)
    assert res.status_code == 422


def test_register_short_password(client):
    """Test registering with a password < 6 chars returns 422 Unprocessable Entity."""
    payload = {
        "username": f"user_{uuid.uuid4().hex[:6]}",
        "email": f"user_{uuid.uuid4().hex[:6]}@example.com",
        "password": "123",  # too short
    }
    res = client.post("/auth/register", json=payload)
    assert res.status_code == 422


def test_login_success(client, user_a):
    """Test login with valid credentials returns 200 OK and JWT access token."""
    res = client.post(
        "/auth/login",
        data={"username": user_a["username"], "password": user_a["password"]},
    )
    assert res.status_code == 200
    data = res.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid_password(client, user_a):
    """Test login with incorrect password returns 401 Unauthorized."""
    res = client.post(
        "/auth/login",
        data={"username": user_a["username"], "password": "WrongPassword!"},
    )
    assert res.status_code == 401
    assert "Invalid credentials" in res.json()["detail"]


def test_login_nonexistent_user(client):
    """Test login with non-existent username returns 401 Unauthorized."""
    res = client.post(
        "/auth/login",
        data={"username": "ghost_user_999", "password": "AnyPassword123!"},
    )
    assert res.status_code == 401
    assert "Invalid credentials" in res.json()["detail"]


def test_get_current_user_profile_success(client, user_a):
    """Test GET /auth/me with valid Bearer token returns 200 OK and user profile."""
    res = client.get("/auth/me", headers=user_a["headers"])
    assert res.status_code == 200
    data = res.json()
    assert data["username"] == user_a["username"]
    assert data["email"] == user_a["email"]


def test_get_current_user_profile_unauthorized(client):
    """Test GET /auth/me without token returns 401 Unauthorized."""
    res = client.get("/auth/me")
    assert res.status_code == 401


def test_get_current_user_profile_invalid_token(client):
    """Test GET /auth/me with malformed token returns 401 Unauthorized."""
    res = client.get("/auth/me", headers={"Authorization": "Bearer invalid_token_123"})
    assert res.status_code == 401
