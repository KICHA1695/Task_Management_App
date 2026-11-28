"""
Task Management CRUD & Ownership Integration Tests
Uses pytest and FastAPI TestClient to test task operations and tenant isolation.
"""


def test_unauthorized_access_to_tasks(client):
    """Test that all task operations require authentication (401 Unauthorized)."""
    assert client.get("/tasks/").status_code == 401
    assert client.post("/tasks/", json={"title": "Test"}).status_code == 401
    assert client.get("/tasks/1").status_code == 401
    assert client.put("/tasks/1", json={"title": "Test"}).status_code == 401
    assert client.delete("/tasks/1").status_code == 401


def test_create_task_success(client, user_a):
    """Test creating a task with valid payload returns 201 Created."""
    payload = {
        "title": "Build Automated Pytest Suite",
        "description": "Cover all endpoints with integration tests",
        "completed": False,
    }
    res = client.post("/tasks/", json=payload, headers=user_a["headers"])
    assert res.status_code == 201
    data = res.json()
    assert data["title"] == payload["title"]
    assert data["description"] == payload["description"]
    assert data["completed"] is False
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data


def test_create_task_missing_title(client, user_a):
    """Test creating a task without title returns 422 Unprocessable Entity."""
    res = client.post(
        "/tasks/",
        json={"description": "Missing title"},
        headers=user_a["headers"],
    )
    assert res.status_code == 422


def test_get_all_tasks(client, user_a):
    """Test retrieving tasks list returns 200 OK and an array."""
    res = client.get("/tasks/", headers=user_a["headers"])
    assert res.status_code == 200
    assert isinstance(res.json(), list)


def test_get_task_by_id_success(client, user_a):
    """Test retrieving an existing task by ID returns 200 OK."""
    # Create task first
    create_res = client.post(
        "/tasks/",
        json={"title": "Task for Single Fetch"},
        headers=user_a["headers"],
    )
    task_id = create_res.json()["id"]

    # Fetch
    res = client.get(f"/tasks/{task_id}", headers=user_a["headers"])
    assert res.status_code == 200
    assert res.json()["id"] == task_id


def test_get_task_not_found(client, user_a):
    """Test fetching a non-existent task ID returns 404 Not Found."""
    res = client.get("/tasks/999999", headers=user_a["headers"])
    assert res.status_code == 404
    assert "not found" in res.json()["detail"].lower()


def test_update_task_success(client, user_a):
    """Test updating task details returns 200 OK with updated attributes."""
    # Create task
    create_res = client.post(
        "/tasks/",
        json={"title": "Initial Title", "completed": False},
        headers=user_a["headers"],
    )
    task_id = create_res.json()["id"]

    # Partial update
    update_res = client.put(
        f"/tasks/{task_id}",
        json={"completed": True, "title": "Updated Title"},
        headers=user_a["headers"],
    )
    assert update_res.status_code == 200
    data = update_res.json()
    assert data["title"] == "Updated Title"
    assert data["completed"] is True


def test_delete_task_success(client, user_a):
    """Test deleting a task returns 204 No Content and subsequent fetch returns 404."""
    # Create task
    create_res = client.post(
        "/tasks/",
        json={"title": "Task to Delete"},
        headers=user_a["headers"],
    )
    task_id = create_res.json()["id"]

    # Delete
    del_res = client.delete(f"/tasks/{task_id}", headers=user_a["headers"])
    assert del_res.status_code == 204

    # Verify deleted
    fetch_res = client.get(f"/tasks/{task_id}", headers=user_a["headers"])
    assert fetch_res.status_code == 404


def test_cross_user_isolation(client, user_a, user_b):
    """
    Rigorously verifies that User B cannot view, edit, or delete User A's task.
    """
    # 1. User A creates a task
    res_a = client.post(
        "/tasks/",
        json={"title": "Alice's Highly Confidential Task"},
        headers=user_a["headers"],
    )
    assert res_a.status_code == 201
    alice_task_id = res_a.json()["id"]

    # 2. User B creates a task
    res_b = client.post(
        "/tasks/",
        json={"title": "Bob's Public Task"},
        headers=user_b["headers"],
    )
    assert res_b.status_code == 201
    bob_task_id = res_b.json()["id"]

    # 3. User B tries to view User A's task -> 404
    assert client.get(f"/tasks/{alice_task_id}", headers=user_b["headers"]).status_code == 404

    # 4. User B tries to update User A's task -> 404
    assert client.put(f"/tasks/{alice_task_id}", json={"title": "Hacked"}, headers=user_b["headers"]).status_code == 404

    # 5. User B tries to delete User A's task -> 404
    assert client.delete(f"/tasks/{alice_task_id}", headers=user_b["headers"]).status_code == 404

    # 6. Verify lists are isolated
    alice_list = [t["id"] for t in client.get("/tasks/", headers=user_a["headers"]).json()]
    bob_list = [t["id"] for t in client.get("/tasks/", headers=user_b["headers"]).json()]

    assert alice_task_id in alice_list
    assert bob_task_id not in alice_list

    assert bob_task_id in bob_list
    assert alice_task_id not in bob_list
