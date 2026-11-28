"""
User-Specific Task Management Automated Test Script
Rigorously tests tenant isolation, ownership boundaries, and unauthorized access rejection.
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

def run_user_tasks_tests():
    print("=" * 60)
    print(" TASK MANAGEMENT API - USER-SPECIFIC TASKS TEST")
    print("=" * 60)

    client = TestClient(app)

    # 1. Test Unauthenticated Access to Tasks -> 401 Unauthorized
    res = client.get("/tasks/")
    assert res.status_code == 401
    print(" [OK] GET /tasks/ (Unauthenticated) -> 401 Unauthorized (Access blocked)")

    res = client.post("/tasks/", json={"title": "Hacker Task"})
    assert res.status_code == 401
    print(" [OK] POST /tasks/ (Unauthenticated) -> 401 Unauthorized (Blocked from creating)")

    # 2. Register & Log In User A (Alice)
    suffix = uuid.uuid4().hex[:6]
    alice_name = f"alice_{suffix}"
    alice_email = f"alice_{suffix}@example.com"
    pwd = "StrongPassword123!"

    client.post("/auth/register", json={"username": alice_name, "email": alice_email, "password": pwd})
    res_login_a = client.post("/auth/login", data={"username": alice_name, "password": pwd})
    token_alice = res_login_a.json()["access_token"]
    headers_alice = {"Authorization": f"Bearer {token_alice}"}
    print(f" [OK] User Alice registered & logged in -> Token obtained")

    # 3. Register & Log In User B (Bob)
    bob_name = f"bob_{suffix}"
    bob_email = f"bob_{suffix}@example.com"
    client.post("/auth/register", json={"username": bob_name, "email": bob_email, "password": pwd})
    res_login_b = client.post("/auth/login", data={"username": bob_name, "password": pwd})
    token_bob = res_login_b.json()["access_token"]
    headers_bob = {"Authorization": f"Bearer {token_bob}"}
    print(f" [OK] User Bob registered & logged in -> Token obtained")

    # 4. Alice creates a task
    alice_task_payload = {"title": "Alice Private Task", "description": "Top secret work"}
    res = client.post("/tasks/", json=alice_task_payload, headers=headers_alice)
    assert res.status_code == 201
    alice_task = res.json()
    alice_task_id = alice_task["id"]
    print(f" [OK] Alice created task #{alice_task_id}: '{alice_task['title']}'")

    # 5. Bob creates a task
    bob_task_payload = {"title": "Bob Public Task", "description": "Bob daily chores"}
    res = client.post("/tasks/", json=bob_task_payload, headers=headers_bob)
    assert res.status_code == 201
    bob_task = res.json()
    bob_task_id = bob_task["id"]
    print(f" [OK] Bob created task #{bob_task_id}: '{bob_task['title']}'")

    # 6. Alice fetches all tasks -> should only see Alice's task
    res_alice_list = client.get("/tasks/", headers=headers_alice)
    assert res_alice_list.status_code == 200
    alice_tasks = res_alice_list.json()
    alice_task_ids = [t["id"] for t in alice_tasks]
    assert alice_task_id in alice_task_ids
    assert bob_task_id not in alice_task_ids
    print(f" [OK] Alice GET /tasks/ -> Only sees her own tasks (Bob's #{bob_task_id} hidden)")

    # 7. Bob fetches all tasks -> should only see Bob's task
    res_bob_list = client.get("/tasks/", headers=headers_bob)
    assert res_bob_list.status_code == 200
    bob_tasks = res_bob_list.json()
    bob_task_ids = [t["id"] for t in bob_tasks]
    assert bob_task_id in bob_task_ids
    assert alice_task_id not in bob_task_ids
    print(f" [OK] Bob GET /tasks/ -> Only sees his own tasks (Alice's #{alice_task_id} hidden)")

    # 8. Cross-Tenant Attack Test: Bob attempts to GET Alice's task -> 404
    res = client.get(f"/tasks/{alice_task_id}", headers=headers_bob)
    assert res.status_code == 404
    print(f" [OK] Bob GET /tasks/{alice_task_id} (Alice's task) -> 404 Not Found (Data protected!)")

    # 9. Cross-Tenant Attack Test: Bob attempts to UPDATE Alice's task -> 404
    res = client.put(f"/tasks/{alice_task_id}", json={"title": "Hacked by Bob"}, headers=headers_bob)
    assert res.status_code == 404
    print(f" [OK] Bob PUT /tasks/{alice_task_id} (Alice's task) -> 404 Not Found (Tamper prevented!)")

    # 10. Cross-Tenant Attack Test: Bob attempts to DELETE Alice's task -> 404
    res = client.delete(f"/tasks/{alice_task_id}", headers=headers_bob)
    assert res.status_code == 404
    print(f" [OK] Bob DELETE /tasks/{alice_task_id} (Alice's task) -> 404 Not Found (Deletion blocked!)")

    # 11. Alice updates and deletes her OWN task -> Success
    res = client.put(f"/tasks/{alice_task_id}", json={"completed": True}, headers=headers_alice)
    assert res.status_code == 200
    print(f" [OK] Alice successfully updated her own task #{alice_task_id}")

    res = client.delete(f"/tasks/{alice_task_id}", headers=headers_alice)
    assert res.status_code == 204
    print(f" [OK] Alice successfully deleted her own task #{alice_task_id}")

    print("=" * 60)
    print(" SUCCESS: Module 7 complete! User-specific task boundaries 100% enforced.")
    print(" You are ready to move on to Module 8 (API Testing with Pytest)!")
    print("=" * 60)
    return True

if __name__ == "__main__":
    run_user_tasks_tests()
