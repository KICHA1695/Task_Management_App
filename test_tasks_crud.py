"""
Task CRUD Operations Automated Test Script
Executes HTTP tests directly against FastAPI endpoints using TestClient.
"""
import sys
from fastapi.testclient import TestClient

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

from app.main import app

def run_crud_tests():
    print("=" * 60)
    print(" TASK MANAGEMENT API - TASK CRUD OPERATIONS TEST")
    print("=" * 60)

    client = TestClient(app)

    # 1. Test Root Endpoint
    res = client.get("/")
    assert res.status_code == 200, f"Expected 200, got {res.status_code}"
    print(f" [OK] GET / -> 200 OK ({res.json()['message']})")

    # 2. Test POST /tasks/ (Create Task)
    payload_1 = {
        "title": "Master FastAPI Framework",
        "description": "Learn routing, dependencies, and Pydantic validation",
        "completed": False,
    }
    res = client.post("/tasks/", json=payload_1)
    assert res.status_code == 201, f"Expected 201, got {res.status_code}: {res.text}"
    task_1 = res.json()
    task_1_id = task_1["id"]
    print(f" [OK] POST /tasks/ -> 201 Created (Task ID: {task_1_id}, Title: '{task_1['title']}')")

    payload_2 = {
        "title": "Configure MySQL Database",
        "description": "Use SQLAlchemy ORM and PyMySQL driver",
        "completed": True,
    }
    res = client.post("/tasks/", json=payload_2)
    assert res.status_code == 201
    task_2_id = res.json()["id"]
    print(f" [OK] POST /tasks/ -> 201 Created (Task ID: {task_2_id})")

    # 3. Test GET /tasks/ (Get All Tasks)
    res = client.get("/tasks/")
    assert res.status_code == 200
    all_tasks = res.json()
    assert len(all_tasks) >= 2
    print(f" [OK] GET /tasks/ -> 200 OK (Retrieved {len(all_tasks)} total tasks)")

    # 4. Test GET /tasks/{id} (Get Task by ID)
    res = client.get(f"/tasks/{task_1_id}")
    assert res.status_code == 200
    assert res.json()["title"] == payload_1["title"]
    print(f" [OK] GET /tasks/{task_1_id} -> 200 OK (Title verified: '{res.json()['title']}')")

    # 5. Test GET /tasks/{id} with Non-Existent ID -> 404 Not Found
    res = client.get("/tasks/999999")
    assert res.status_code == 404
    print(f" [OK] GET /tasks/999999 -> 404 Not Found (Correctly rejected invalid ID)")

    # 6. Test PUT /tasks/{id} (Update Task)
    update_payload = {
        "completed": True,
        "description": "Completed FastAPI routing and Pydantic validation successfully!"
    }
    res = client.put(f"/tasks/{task_1_id}", json=update_payload)
    assert res.status_code == 200
    updated_data = res.json()
    assert updated_data["completed"] is True
    print(f" [OK] PUT /tasks/{task_1_id} -> 200 OK (Updated completed status to: {updated_data['completed']})")

    # 7. Test DELETE /tasks/{id} (Delete Task)
    res = client.delete(f"/tasks/{task_2_id}")
    assert res.status_code == 204
    print(f" [OK] DELETE /tasks/{task_2_id} -> 204 No Content (Deleted task {task_2_id})")

    # 8. Verify Deleted Task Returns 404
    res = client.get(f"/tasks/{task_2_id}")
    assert res.status_code == 404
    print(f" [OK] Verification GET /tasks/{task_2_id} -> 404 Not Found (Confirmed deletion)")

    print("=" * 60)
    print(" SUCCESS: Module 5 complete! All Task CRUD endpoints are working perfectly.")
    print(" You are ready to move on to Module 6 (User Authentication & JWT)!")
    print("=" * 60)
    return True

if __name__ == "__main__":
    run_crud_tests()
