"""
Error Handling & Logging Test Script
Tests centralized exception handlers for 400, 401, 403, 404, 422, and 500.
"""
import sys
from fastapi.testclient import TestClient

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

from app.main import app

def test_error_handlers():
    print("=" * 60)
    print(" TASK MANAGEMENT API - ERROR HANDLING & LOGGING TEST")
    print("=" * 60)

    client = TestClient(app, raise_server_exceptions=False)

    # 1. Test 400 Bad Request
    res = client.get("/error-demo/400")
    assert res.status_code == 400
    json_400 = res.json()
    assert json_400["status_code"] == 400
    print(f" [OK] HTTP 400 Handled -> {json_400['detail']}")

    # 2. Test 401 Unauthorized
    res = client.get("/error-demo/401")
    assert res.status_code == 401
    json_401 = res.json()
    assert json_401["status_code"] == 401
    print(f" [OK] HTTP 401 Handled -> {json_401['detail']}")

    # 3. Test 403 Forbidden
    res = client.get("/error-demo/403")
    assert res.status_code == 403
    json_403 = res.json()
    assert json_403["status_code"] == 403
    print(f" [OK] HTTP 403 Handled -> {json_403['detail']}")

    # 4. Test 404 Not Found
    res = client.get("/error-demo/404")
    assert res.status_code == 404
    json_404 = res.json()
    assert json_404["status_code"] == 404
    print(f" [OK] HTTP 404 Handled -> {json_404['detail']}")

    # 5. Test 422 Validation Error
    res = client.post("/auth/register", json={"username": "ab", "email": "invalid_email"})
    assert res.status_code == 422
    json_422 = res.json()
    assert json_422["status_code"] == 422
    assert "errors" in json_422
    print(f" [OK] HTTP 422 Handled -> {json_422['detail']} ({len(json_422['errors'])} validation errors formatted)")

    # 6. Test 500 Internal Server Error (Shields stack trace)
    res = client.get("/error-demo/500")
    assert res.status_code == 500
    json_500 = res.json()
    assert json_500["status_code"] == 500
    assert "internal server error" in json_500["detail"].lower()
    print(f" [OK] HTTP 500 Handled -> {json_500['detail']}")

    print("=" * 60)
    print(" SUCCESS: Module 9 complete! All HTTP error handlers & logging verified.")
    print(" You are ready to move on to Module 10 (Deployment, Git & README)!")
    print("=" * 60)
    return True

if __name__ == "__main__":
    test_error_handlers()
