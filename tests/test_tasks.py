import pytest

@pytest.fixture
def setup_data(client):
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
    
    # Create project for User A
    proj_resp = client.post(
        "/api/projects",
        json={"name": "Project A", "description": "Desc A"},
        headers={"Authorization": f"Bearer {token_a}"}
    )
    project_id_a = proj_resp.json()["id"]

    return {
        "headers_a": {"Authorization": f"Bearer {token_a}"},
        "headers_b": {"Authorization": f"Bearer {token_b}"},
        "project_id_a": project_id_a
    }

def test_create_task(client, setup_data):
    # Create task for project A (User A owns it)
    response = client.post(
        f"/api/projects/{setup_data['project_id_a']}/tasks",
        json={"title": "Task 1", "description": "Do this", "status": "TODO"},
        headers=setup_data["headers_a"]
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Task 1"
    assert data["status"] == "TODO"
    assert data["project_id"] == setup_data["project_id_a"]

def test_create_task_unauthorized_project(client, setup_data):
    # User B tries to create a task in User A's project -> 403
    response = client.post(
        f"/api/projects/{setup_data['project_id_a']}/tasks",
        json={"title": "Malicious Task", "status": "TODO"},
        headers=setup_data["headers_b"]
    )
    assert response.status_code == 403

def test_list_tasks(client, setup_data):
    # User A creates a task
    client.post(
        f"/api/projects/{setup_data['project_id_a']}/tasks",
        json={"title": "Task 1", "status": "TODO"},
        headers=setup_data["headers_a"]
    )
    # User A lists tasks
    response = client.get(
        f"/api/projects/{setup_data['project_id_a']}/tasks",
        headers=setup_data["headers_a"]
    )
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Task 1"

    # User B tries to list tasks of User A's project -> 403
    response = client.get(
        f"/api/projects/{setup_data['project_id_a']}/tasks",
        headers=setup_data["headers_b"]
    )
    assert response.status_code == 403

def test_task_crud_and_access_control(client, setup_data):
    headers_a = setup_data["headers_a"]
    headers_b = setup_data["headers_b"]
    project_id = setup_data["project_id_a"]
    
    # Create task
    task_resp = client.post(
        f"/api/projects/{project_id}/tasks",
        json={"title": "Task A", "status": "TODO"},
        headers=headers_a
    )
    task_id = task_resp.json()["id"]
    
    # User B tries to GET User A's task -> 403
    get_b = client.get(f"/api/tasks/{task_id}", headers=headers_b)
    assert get_b.status_code == 403
    
    # User A gets own task -> 200
    get_a = client.get(f"/api/tasks/{task_id}", headers=headers_a)
    assert get_a.status_code == 200
    assert get_a.json()["title"] == "Task A"
    
    # User B tries to UPDATE User A's task -> 403
    put_b = client.put(f"/api/tasks/{task_id}", json={"status": "IN_PROGRESS"}, headers=headers_b)
    assert put_b.status_code == 403
    
    # User A updates own task -> 200
    put_a = client.put(f"/api/tasks/{task_id}", json={"status": "IN_PROGRESS", "title": "Updated Task A"}, headers=headers_a)
    assert put_a.status_code == 200
    assert put_a.json()["status"] == "IN_PROGRESS"
    assert put_a.json()["title"] == "Updated Task A"
    
    # User B tries to DELETE User A's task -> 403
    del_b = client.delete(f"/api/tasks/{task_id}", headers=headers_b)
    assert del_b.status_code == 403
    
    # User A deletes own task -> 204
    del_a = client.delete(f"/api/tasks/{task_id}", headers=headers_a)
    assert del_a.status_code == 204
    
    # Get task now -> 404
    get_none = client.get(f"/api/tasks/{task_id}", headers=headers_a)
    assert get_none.status_code == 404

def test_task_cascading_delete(client, setup_data):
    headers_a = setup_data["headers_a"]
    project_id = setup_data["project_id_a"]
    
    # Create task
    task_resp = client.post(
        f"/api/projects/{project_id}/tasks",
        json={"title": "Cascade Task", "status": "TODO"},
        headers=headers_a
    )
    task_id = task_resp.json()["id"]
    
    # Verify task exists
    get_resp = client.get(f"/api/tasks/{task_id}", headers=headers_a)
    assert get_resp.status_code == 200
    
    # Delete the parent project
    del_proj = client.delete(f"/api/projects/{project_id}", headers=headers_a)
    assert del_proj.status_code == 204
    
    # Verify task was deleted automatically (Cascade Delete)
    get_task_deleted = client.get(f"/api/tasks/{task_id}", headers=headers_a)
    assert get_task_deleted.status_code == 404

def test_task_input_validation(client, setup_data):
    headers_a = setup_data["headers_a"]
    project_id = setup_data["project_id_a"]
    
    # Empty title
    resp_empty = client.post(
        f"/api/projects/{project_id}/tasks",
        json={"title": "", "status": "TODO"},
        headers=headers_a
    )
    assert resp_empty.status_code == 400
    
    # Invalid status
    resp_invalid = client.post(
        f"/api/projects/{project_id}/tasks",
        json={"title": "Valid Title", "status": "NOT_A_VALID_STATUS"},
        headers=headers_a
    )
    assert resp_invalid.status_code == 400
