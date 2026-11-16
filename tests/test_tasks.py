import json


def test_create_task_success(client):
    """Test creating a task linked to an existing project."""
    # First create a project
    proj_res = client.post("/api/projects", json={"project_name": "Task Test Project"})
    pid = proj_res.get_json()["data"]["project_id"]

    # Create member
    mem_res = client.post("/api/members", json={"name": "Dev One", "email": "dev1@example.com", "role": "Dev"})
    mid = mem_res.get_json()["data"]["member_id"]

    task_payload = {
        "title": "Design Database Schema",
        "description": "Create MongoDB collections and indexes",
        "project_id": pid,
        "assigned_member_id": mid,
        "priority": "High",
        "status": "In Progress",
        "due_date": "2026-03-15"
    }
    response = client.post("/api/tasks", json=task_payload)
    assert response.status_code == 201

    res_data = response.get_json()
    assert res_data["success"] is True
    task = res_data["data"]
    assert task["title"] == "Design Database Schema"
    assert task["project_id"] == pid
    assert task["assigned_member_id"] == mid
    assert task["priority"] == "High"
    assert task["status"] == "In Progress"
    assert "task_id" in task


def test_create_task_missing_or_invalid_project(client):
    """Test creating task with missing project or non-existent project."""
    # Missing project_id
    res_missing = client.post("/api/tasks", json={"title": "No Project"})
    assert res_missing.status_code == 400

    # Non-existent project ObjectId
    fake_pid = "507f1f77bcf86cd799439011"
    res_fake = client.post("/api/tasks", json={"title": "Fake Project Task", "project_id": fake_pid})
    assert res_fake.status_code == 400
    assert "does not exist" in res_fake.get_json()["error"].lower()


def test_create_task_invalid_status_and_priority(client):
    """Test validating task status and priority enums."""
    proj_res = client.post("/api/projects", json={"project_name": "Enum Test Project"})
    pid = proj_res.get_json()["data"]["project_id"]

    # Invalid status
    res_status = client.post("/api/tasks", json={
        "title": "Invalid Status",
        "project_id": pid,
        "status": "Blocked"  # Not allowed
    })
    assert res_status.status_code == 400

    # Invalid priority
    res_prio = client.post("/api/tasks", json={
        "title": "Invalid Priority",
        "project_id": pid,
        "priority": "Critical"  # Not allowed (must be Low, Medium, High)
    })
    assert res_prio.status_code == 400


def test_filter_tasks(client):
    """Test filtering tasks by status and priority."""
    proj_res = client.post("/api/projects", json={"project_name": "Filter Project"})
    pid = proj_res.get_json()["data"]["project_id"]

    client.post("/api/tasks", json={"title": "Task 1", "project_id": pid, "status": "To Do", "priority": "Low"})
    client.post("/api/tasks", json={"title": "Task 2", "project_id": pid, "status": "Completed", "priority": "High"})
    client.post("/api/tasks", json={"title": "Task 3", "project_id": pid, "status": "Completed", "priority": "Low"})

    # Filter by status=Completed
    res_status = client.get(f"/api/tasks?status=Completed")
    assert res_status.status_code == 200
    assert len(res_status.get_json()["data"]) == 2

    # Filter by priority=High
    res_prio = client.get(f"/api/tasks?priority=High")
    assert res_prio.status_code == 200
    assert len(res_prio.get_json()["data"]) == 1
    assert res_prio.get_json()["data"][0]["title"] == "Task 2"


def test_update_and_delete_task(client):
    """Test updating and deleting task."""
    proj_res = client.post("/api/projects", json={"project_name": "Lifecycle Project"})
    pid = proj_res.get_json()["data"]["project_id"]

    create_res = client.post("/api/tasks", json={"title": "Draft Task", "project_id": pid})
    tid = create_res.get_json()["data"]["task_id"]

    # Update
    update_res = client.put(f"/api/tasks/{tid}", json={"status": "Completed", "title": "Done Task"})
    assert update_res.status_code == 200
    assert update_res.get_json()["data"]["status"] == "Completed"

    # Delete
    del_res = client.delete(f"/api/tasks/{tid}")
    assert del_res.status_code == 200

    # Verify 404
    fetch_res = client.get(f"/api/tasks/{tid}")
    assert fetch_res.status_code == 404


def test_dashboard_stats_endpoint(client):
    """Test dashboard aggregation endpoint /api/dashboard/stats."""
    proj_res = client.post("/api/projects", json={"project_name": "Stats Project", "status": "In Progress"})
    pid = proj_res.get_json()["data"]["project_id"]

    client.post("/api/members", json={"name": "Alice", "email": "alice@test.com", "role": "Dev"})
    client.post("/api/tasks", json={"title": "T1", "project_id": pid, "status": "Completed"})
    client.post("/api/tasks", json={"title": "T2", "project_id": pid, "status": "To Do"})

    stats_res = client.get("/api/dashboard/stats")
    assert stats_res.status_code == 200
    data = stats_res.get_json()["data"]

    assert data["projects"]["total"] >= 1
    assert data["members"]["total"] >= 1
    assert data["tasks"]["total"] >= 2
    assert data["tasks"]["completed"] >= 1
    assert data["tasks"]["pending"] >= 1
    assert isinstance(data["project_task_breakdown"], list)
