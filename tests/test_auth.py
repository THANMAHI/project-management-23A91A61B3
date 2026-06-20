def test_register_user(client):
    response = client.post(
        "/api/auth/register",
        json={"email": "newuser@example.com", "password": "securepassword"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "newuser@example.com"
    assert "id" in data
    assert "password_hash" not in data

def test_register_duplicate_email(client):
    client.post(
        "/api/auth/register",
        json={"email": "dup@example.com", "password": "password123"}
    )
    response = client.post(
        "/api/auth/register",
        json={"email": "dup@example.com", "password": "password123"}
    )
    assert response.status_code == 409
    assert "Email already registered" in response.json()["detail"]

def test_register_validation_error(client):
    # Missing password field
    response = client.post(
        "/api/auth/register",
        json={"email": "invalid@example.com"}
    )
    assert response.status_code == 400
    assert "Input validation failed" in response.json()["error"]
    
    # Password too short (less than 6 chars)
    response = client.post(
        "/api/auth/register",
        json={"email": "invalid@example.com", "password": "123"}
    )
    assert response.status_code == 400

def test_login_success(client):
    client.post(
        "/api/auth/register",
        json={"email": "login@example.com", "password": "password123"}
    )
    response = client.post(
        "/api/auth/login",
        json={"email": "login@example.com", "password": "password123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_invalid_credentials(client):
    response = client.post(
        "/api/auth/login",
        json={"email": "nonexistent@example.com", "password": "wrongpassword"}
    )
    assert response.status_code == 401
    assert "Invalid email or password" in response.json()["detail"]

def test_get_current_user_profile(client):
    client.post(
        "/api/auth/register",
        json={"email": "profile@example.com", "password": "password123"}
    )
    login_resp = client.post(
        "/api/auth/login",
        json={"email": "profile@example.com", "password": "password123"}
    )
    token = login_resp.json()["access_token"]
    
    response = client.get(
        "/api/users/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert response.json()["email"] == "profile@example.com"
    assert "id" in response.json()

def test_get_profile_unauthorized(client):
    # No Auth Header
    response = client.get("/api/users/me")
    assert response.status_code == 401
    
    # Invalid token format/signature
    response = client.get(
        "/api/users/me",
        headers={"Authorization": "Bearer invalid_token_value"}
    )
    assert response.status_code == 401
