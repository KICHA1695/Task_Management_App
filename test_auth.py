"""
User Authentication Automated Test Script
Tests registration, duplicate detection, password hashing, JWT login, and protected endpoints.
"""
import sys
import uuid
from fastapi.testclient import TestClient

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

from app.main import app

def run_auth_tests():
    print("=" * 60)
    print(" TASK MANAGEMENT API - AUTHENTICATION & JWT TEST")
    print("=" * 60)

    client = TestClient(app)

    # Use unique username/email so test is idempotent on multiple runs
    random_suffix = uuid.uuid4().hex[:6]
    test_username = f"user_{random_suffix}"
    test_email = f"user_{random_suffix}@example.com"
    test_password = "SecurePassword123!"

    # 1. Test User Registration (POST /auth/register)
    reg_payload = {
        "username": test_username,
        "email": test_email,
        "password": test_password,
    }
    res = client.post("/auth/register", json=reg_payload)
    assert res.status_code == 201, f"Expected 201, got {res.status_code}: {res.text}"
    user_data = res.json()
    assert user_data["username"] == test_username
    assert "hashed_password" not in user_data
    print(f" [OK] POST /auth/register -> 201 Created (User: '{test_username}', ID: {user_data['id']})")

    # 2. Test Duplicate Email Validation
    dup_email_payload = {
        "username": f"another_{random_suffix}",
        "email": test_email,  # duplicate
        "password": test_password,
    }
    res = client.post("/auth/register", json=dup_email_payload)
    assert res.status_code == 400
    assert "Email is already registered" in res.json()["detail"]
    print(" [OK] POST /auth/register -> 400 Bad Request (Correctly rejected duplicate email)")

    # 3. Test Duplicate Username Validation
    dup_user_payload = {
        "username": test_username,  # duplicate
        "email": f"different_{random_suffix}@example.com",
        "password": test_password,
    }
    res = client.post("/auth/register", json=dup_user_payload)
    assert res.status_code == 400
    assert "Username is already taken" in res.json()["detail"]
    print(" [OK] POST /auth/register -> 400 Bad Request (Correctly rejected duplicate username)")

    # 4. Test Invalid Login (Wrong Password)
    bad_login_data = {"username": test_username, "password": "WrongPassword!"}
    res = client.post("/auth/login", data=bad_login_data)
    assert res.status_code == 401
    print(" [OK] POST /auth/login -> 401 Unauthorized (Rejected incorrect password)")

    # 5. Test Successful Login (POST /auth/login)
    valid_login_data = {"username": test_username, "password": test_password}
    res = client.post("/auth/login", data=valid_login_data)
    assert res.status_code == 200, f"Expected 200, got {res.status_code}: {res.text}"
    token_json = res.json()
    assert "access_token" in token_json
    assert token_json["token_type"] == "bearer"
    token = token_json["access_token"]
    print(f" [OK] POST /auth/login -> 200 OK (Issued JWT token: {token[:20]}...)")

    # 6. Test Protected Endpoint Without Token -> 401
    res = client.get("/auth/me")
    assert res.status_code == 401
    print(" [OK] GET /auth/me (No token) -> 401 Unauthorized (Access denied as expected)")

    # 7. Test Protected Endpoint With Malformed Token -> 401
    res = client.get("/auth/me", headers={"Authorization": "Bearer invalid_gibberish_token"})
    assert res.status_code == 401
    print(" [OK] GET /auth/me (Invalid token) -> 401 Unauthorized (Fake token blocked)")

    # 8. Test Protected Endpoint With Valid Bearer Token (GET /auth/me)
    headers = {"Authorization": f"Bearer {token}"}
    res = client.get("/auth/me", headers=headers)
    assert res.status_code == 200
    me = res.json()
    assert me["username"] == test_username
    assert me["email"] == test_email
    print(f" [OK] GET /auth/me (Valid token) -> 200 OK (Authenticated as: '{me['username']}')")

    print("=" * 60)
    print(" SUCCESS: Module 6 complete! Authentication & JWT security fully operational.")
    print(" You are ready to move on to Module 7 (User-Specific Task Management)!")
    print("=" * 60)
    return True

if __name__ == "__main__":
    run_auth_tests()
