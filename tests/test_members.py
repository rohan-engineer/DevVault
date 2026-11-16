import json


def test_create_member_success(client):
    """Test creating a new team member successfully."""
    payload = {
        "name": "Jane Developer",
        "email": "jane@example.com",
        "role": "Frontend Architect",
        "skills": ["JavaScript", "Bootstrap", "React"]
    }
    response = client.post("/api/members", json=payload)
    assert response.status_code == 201

    res_data = response.get_json()
    assert res_data["success"] is True
    member = res_data["data"]
    assert member["name"] == "Jane Developer"
    assert member["email"] == "jane@example.com"
    assert "member_id" in member
    assert len(member["skills"]) == 3


def test_create_member_invalid_email(client):
    """Test creating member with invalid email returns 400."""
    payload = {
        "name": "Bob",
        "email": "invalid-email-address",
        "role": "QA"
    }
    response = client.post("/api/members", json=payload)
    assert response.status_code == 400
    res_data = response.get_json()
    assert res_data["success"] is False
    assert "valid email" in res_data["error"].lower()


def test_create_member_duplicate_email(client):
    """Test duplicate email prevention."""
    payload = {
        "name": "User One",
        "email": "shared@example.com",
        "role": "Dev"
    }
    res1 = client.post("/api/members", json=payload)
    assert res1.status_code == 201

    # Attempt second member with identical email
    payload2 = {
        "name": "User Two",
        "email": "shared@example.com",
        "role": "DevOps"
    }
    res2 = client.post("/api/members", json=payload2)
    assert res2.status_code == 400
    assert "already exists" in res2.get_json()["error"].lower()


def test_get_members_and_search(client):
    """Test retrieving members and searching by name."""
    client.post("/api/members", json={"name": "Alice Smith", "email": "alice@example.com", "role": "Dev"})
    client.post("/api/members", json={"name": "Bob Jones", "email": "bob@example.com", "role": "Dev"})

    res = client.get("/api/members?search=alice")
    assert res.status_code == 200
    data = res.get_json()
    assert len(data["data"]) == 1
    assert data["data"][0]["name"] == "Alice Smith"


def test_update_member(client):
    """Test updating member details."""
    create_res = client.post("/api/members", json={"name": "Charlie", "email": "charlie@example.com", "role": "Junior"})
    mid = create_res.get_json()["data"]["member_id"]

    update_res = client.put(f"/api/members/{mid}", json={"role": "Senior Engineer", "skills": "Python, AWS"})
    assert update_res.status_code == 200
    updated = update_res.get_json()["data"]
    assert updated["role"] == "Senior Engineer"
    assert "AWS" in updated["skills"]


def test_delete_member(client):
    """Test deleting member."""
    create_res = client.post("/api/members", json={"name": "Temp", "email": "temp@example.com", "role": "Intern"})
    mid = create_res.get_json()["data"]["member_id"]

    del_res = client.delete(f"/api/members/{mid}")
    assert del_res.status_code == 200
    assert del_res.get_json()["success"] is True

    # Confirm deletion
    get_res = client.get(f"/api/members/{mid}")
    assert get_res.status_code == 404


def test_assign_project_to_member(client):
    """Test assigning an existing project to a team member."""
    proj_res = client.post("/api/projects", json={"project_name": "Assigned Project"})
    pid = proj_res.get_json()["data"]["project_id"]

    mem_res = client.post("/api/members", json={"name": "Assignee", "email": "assignee@example.com", "role": "Lead"})
    mid = mem_res.get_json()["data"]["member_id"]

    assign_res = client.post(f"/api/members/{mid}/assign-project", json={"project_id": pid})
    assert assign_res.status_code == 200
    assigned_member = assign_res.get_json()["data"]
    assert pid in assigned_member["assigned_projects"]
