import json


def test_create_project_success(client):
    """Test successful project creation."""
    payload = {
        "project_name": "DevVault API",
        "description": "Developer project management REST API",
        "technology_stack": ["Python", "Flask", "MongoDB"],
        "status": "In Progress",
        "start_date": "2026-01-01",
        "deadline": "2026-06-30"
    }
    response = client.post("/api/projects", json=payload)
    assert response.status_code == 201

    res_data = response.get_json()
    assert res_data["success"] is True
    project = res_data["data"]
    assert project["project_name"] == "DevVault API"
    assert project["status"] == "In Progress"
    assert "project_id" in project
    assert len(project["technology_stack"]) == 3


def test_create_project_missing_name(client):
    """Test creating project without name returns 400."""
    payload = {
        "description": "No name provided",
        "status": "Planning"
    }
    response = client.post("/api/projects", json=payload)
    assert response.status_code == 400
    res_data = response.get_json()
    assert res_data["success"] is False
    assert "required" in res_data["error"].lower()


def test_create_project_invalid_status(client):
    """Test creating project with invalid status returns 400."""
    payload = {
        "project_name": "Invalid Status Project",
        "status": "Archived"  # Not allowed
    }
    response = client.post("/api/projects", json=payload)
    assert response.status_code == 400
    res_data = response.get_json()
    assert res_data["success"] is False
    assert "invalid status" in res_data["error"].lower()


def test_get_all_projects_and_pagination(client):
    """Test listing projects with pagination."""
    # Create 3 projects
    for i in range(1, 4):
        client.post("/api/projects", json={"project_name": f"Project {i}", "status": "Planning"})

    # Fetch page 1 with limit 2
    response = client.get("/api/projects?page=1&limit=2")
    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert len(data["data"]) == 2
    assert data["pagination"]["total"] == 3
    assert data["pagination"]["total_pages"] == 2
    assert data["pagination"]["has_next"] is True


def test_search_projects_by_name(client):
    """Test searching projects by case-insensitive name."""
    client.post("/api/projects", json={"project_name": "Alpha Portal"})
    client.post("/api/projects", json={"project_name": "Beta Engine"})

    response = client.get("/api/projects?search=alpha")
    assert response.status_code == 200
    data = response.get_json()
    assert len(data["data"]) == 1
    assert data["data"][0]["project_name"] == "Alpha Portal"


def test_get_project_by_id_and_invalid_id(client):
    """Test retrieving single project and validating invalid ObjectId."""
    # Invalid ObjectId format
    res_invalid = client.get("/api/projects/123-not-valid")
    assert res_invalid.status_code == 400
    assert res_invalid.get_json()["success"] is False

    # Create and fetch valid
    create_res = client.post("/api/projects", json={"project_name": "Specific Project"})
    proj_id = create_res.get_json()["data"]["project_id"]

    res_valid = client.get(f"/api/projects/{proj_id}")
    assert res_valid.status_code == 200
    assert res_valid.get_json()["data"]["project_name"] == "Specific Project"

    # Non-existent valid ObjectId (24 hex characters)
    fake_id = "507f1f77bcf86cd799439011"
    res_not_found = client.get(f"/api/projects/{fake_id}")
    assert res_not_found.status_code == 404


def test_update_project(client):
    """Test updating project fields."""
    create_res = client.post("/api/projects", json={"project_name": "Old Name", "status": "Planning"})
    proj_id = create_res.get_json()["data"]["project_id"]

    update_payload = {
        "project_name": "New Name",
        "status": "Completed",
        "description": "Updated project description"
    }
    update_res = client.put(f"/api/projects/{proj_id}", json=update_payload)
    assert update_res.status_code == 200
    updated = update_res.get_json()["data"]
    assert updated["project_name"] == "New Name"
    assert updated["status"] == "Completed"
    assert updated["description"] == "Updated project description"


def test_delete_project(client):
    """Test deleting project."""
    create_res = client.post("/api/projects", json={"project_name": "To Delete"})
    proj_id = create_res.get_json()["data"]["project_id"]

    del_res = client.delete(f"/api/projects/{proj_id}")
    assert del_res.status_code == 200
    assert del_res.get_json()["success"] is True

    # Verify not found after deletion
    fetch_res = client.get(f"/api/projects/{proj_id}")
    assert fetch_res.status_code == 404
