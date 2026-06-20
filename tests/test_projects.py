import pytest

@pytest.fixture
def auth_headers(client):
    # Register & Login User A
    client.post(
        "/api/auth/register",
        json={"email": "usera@example.com", "password": "password123"}
    )
    login_resp = client.post(
        "/api/auth/login",
        json={"email": "usera@example.com", "password": "password123"}
    )
    token_a = login_resp.json()["access_token"]
    
    # Register & Login User B
    client.post(
        "/api/auth/register",
        json={"email": "userb@example.com", "password": "password123"}
    )
    login_resp_b = client.post(
        "/api/auth/login",
        json={"email": "userb@example.com", "password": "password123"}
    )
    token_b = login_resp_b.json()["access_token"]
    
    return {
        "user_a": {"Authorization": f"Bearer {token_a}"},
        "user_b": {"Authorization": f"Bearer {token_b}"}
    }

def test_create_project(client, auth_headers):
    headers = auth_headers["user_a"]
    response = client.post(
        "/api/projects",
        json={"name": "Project A", "description": "Desc A"},
        headers=headers
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Project A"
    assert "id" in data
    assert "owner_id" in data

def test_list_projects_tenant_isolation(client, auth_headers):
    # User A creates a project
    client.post(
        "/api/projects",
        json={"name": "Project A", "description": "Desc A"},
        headers=auth_headers["user_a"]
    )
    # User B creates a project
    client.post(
        "/api/projects",
        json={"name": "Project B", "description": "Desc B"},
        headers=auth_headers["user_b"]
    )
    
    # User A lists projects
    response = client.get("/api/projects", headers=auth_headers["user_a"])
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Project A"
    
    # User B lists projects
    response = client.get("/api/projects", headers=auth_headers["user_b"])
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Project B"

def test_project_crud_and_access_control(client, auth_headers):
    headers_a = auth_headers["user_a"]
    headers_b = auth_headers["user_b"]
    
    # User A creates a project
    create_resp = client.post(
        "/api/projects",
        json={"name": "Project A", "description": "Desc A"},
        headers=headers_a
    )
    project_id = create_resp.json()["id"]
    
    # User B tries to GET User A's project -> 403
    get_resp_b = client.get(f"/api/projects/{project_id}", headers=headers_b)
    assert get_resp_b.status_code == 403
    
    # User A gets own project -> 200
    get_resp_a = client.get(f"/api/projects/{project_id}", headers=headers_a)
    assert get_resp_a.status_code == 200
    assert get_resp_a.json()["name"] == "Project A"
    
    # User B tries to UPDATE User A's project -> 403
    put_resp_b = client.put(f"/api/projects/{project_id}", json={"name": "Hacked name"}, headers=headers_b)
    assert put_resp_b.status_code == 403
    
    # User A updates own project -> 200
    put_resp_a = client.put(f"/api/projects/{project_id}", json={"name": "Updated name"}, headers=headers_a)
    assert put_resp_a.status_code == 200
    assert put_resp_a.json()["name"] == "Updated name"
    
    # User B tries to DELETE User A's project -> 403
    del_resp_b = client.delete(f"/api/projects/{project_id}", headers=headers_b)
    assert del_resp_b.status_code == 403
    
    # User A deletes own project -> 204
    del_resp_a = client.delete(f"/api/projects/{project_id}", headers=headers_a)
    assert del_resp_a.status_code == 204
    
    # Get project now -> 404
    get_nonexistent = client.get(f"/api/projects/{project_id}", headers=headers_a)
    assert get_nonexistent.status_code == 404

def test_project_input_validation(client, auth_headers):
    # Empty name
    response = client.post(
        "/api/projects",
        json={"name": "", "description": "Desc"},
        headers=auth_headers["user_a"]
    )
    assert response.status_code == 400
    assert "Input validation failed" in response.json()["error"]
