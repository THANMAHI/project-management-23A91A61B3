# Containerized Project Management API

A robust, containerized RESTful API for project and task management built with Python, FastAPI, SQLAlchemy, PostgreSQL, and JWT Authentication.

The system utilizes a structured layered architecture and the Repository design pattern to decouple database mutations and domain business logic from the routing/controller layer.

## Architecture & Design Pattern

The application is structured into clearly separated layers:
- **Models**: Defines database tables and relationships (using SQLAlchemy 2.0 type mappings).
- **Repositories**: Encapsulates all query definitions and ORM calls, mediating data access.
- **Services**: Manages core business logic, cryptographic hashing, and authorization/tenant ownership checks.
- **Routers**: Handles HTTP request parsing, input validation (Pydantic schemas), and maps standard HTTP verbs to services.

```
[API Client] ---> [Routers] ---> [Services] ---> [Repositories] ---> [SQLAlchemy Models] ---> [PostgreSQL]
```

## Quick Start Setup (Docker Compose)

The setup requires **Docker** and **Docker Compose** installed on your system. 

1. **Clone the repository and enter the directory**:
   ```bash
   cd "Project Management"
   ```

2. **Run Docker Compose**:
   To build the API image and start both the PostgreSQL database and FastAPI server:
   ```bash
   docker-compose up --build
   ```
   *The database container runs a healthcheck on startup, and the API container waits for PostgreSQL to become fully healthy before starting.*

3. **Explore OpenAPI Documentation**:
   Once the containers are up, access the automated interactive documentation:
   - **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
   - **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## Seeded Test Credentials

For automated evaluation and testing, the database is automatically seeded on startup with the following credentials if the database is empty:

* **Email**: `test@example.com`
* **Password**: `testpassword`

A test project named **"Seeded Project"** owned by this user is also created.

---

## Running the Automated Test Suite

We have written a comprehensive integration test suite using `pytest` and an isolated in-memory SQLite database configuration.

To run the test suite inside the running API container:
```bash
docker exec -it pm_fastapi_api pytest
```

---

## API Endpoints

### 1. Authentication (Public Routes)
* **POST `/api/auth/register`**: Registers a new user.
  - **Request Body**:
    ```json
    {
      "email": "user@example.com",
      "password": "securepassword"
    }
    ```
  - **Response (201 Created)**: Returns the created user object (excluding the password hash).
* **POST `/api/auth/login`**: Authenticates a user and issues a JWT token.
  - **Request Body**:
    ```json
    {
      "email": "user@example.com",
      "password": "securepassword"
    }
    ```
  - **Response (200 OK)**:
    ```json
    {
      "access_token": "eyJhbGci...",
      "token_type": "bearer"
    }
    ```

### 2. User Profile (Protected Route)
* **GET `/api/users/me`**: Retrieves the profile details of the currently authenticated user.
  - **Headers**: `Authorization: Bearer <token>`
  - **Response (200 OK)**:
    ```json
    {
      "id": 1,
      "email": "user@example.com",
      "created_at": "2026-06-20T04:00:00Z",
      "updated_at": "2026-06-20T04:00:00Z"
    }
    ```

### 3. Projects (Protected Routes)
* **POST `/api/projects`**: Creates a new project.
  - **Headers**: `Authorization: Bearer <token>`
  - **Request Body**:
    ```json
    {
      "name": "New Project",
      "description": "Project Description"
    }
    ```
  - **Response (201 Created)**: Returns full project JSON including `id` and `owner_id`.
* **GET `/api/projects`**: Lists projects owned by the authenticated user.
  - **Headers**: `Authorization: Bearer <token>`
  - **Response (200 OK)**: Array of projects. *Returns only projects where owner matches user ID.*
* **GET `/api/projects/{id}`**: Retrieves a specific project.
  - **Headers**: `Authorization: Bearer <token>`
  - **Response (200 OK)**: Project details. *Returns 403 Forbidden if accessed by another user.*
* **PUT `/api/projects/{id}`**: Updates a project.
  - **Headers**: `Authorization: Bearer <token>`
  - **Request Body**: Fields to update (`name`, `description`).
  - **Response (200 OK)**: Updated project details. *Verifies ownership.*
* **DELETE `/api/projects/{id}`**: Deletes a project.
  - **Headers**: `Authorization: Bearer <token>`
  - **Response (204 No Content)**. *Verifies ownership. Automatically triggers a cascade delete in the database, deleting all nested tasks.*

### 4. Project Tasks (Protected Routes)
* **POST `/api/projects/{projectId}/tasks`**: Creates a new task nested in a project.
  - **Headers**: `Authorization: Bearer <token>`
  - **Request Body**:
    ```json
    {
      "title": "Task Title",
      "description": "Task Description",
      "status": "TODO",
      "due_date": "2026-06-30T12:00:00Z"
    }
    ```
  - **Response (201 Created)**: Returns the task object. *Verifies project ownership before allowing creation.*
* **GET `/api/projects/{projectId}/tasks`**: Lists all tasks associated with a project.
  - **Headers**: `Authorization: Bearer <token>`
  - **Response (200 OK)**: Array of tasks. *Verifies project ownership.*

### 5. Task Management (Protected Routes)
* **GET `/api/tasks/{id}`**: Retrieves a specific task.
  - **Headers**: `Authorization: Bearer <token>`
  - **Response (200 OK)**: Task details. *Verifies ownership of the task's parent project.*
* **PUT `/api/tasks/{id}`**: Updates a specific task's parameters (e.g. status, title).
  - **Headers**: `Authorization: Bearer <token>`
  - **Request Body**: Fields to update (`title`, `description`, `status`, `due_date`). Status must be one of `TODO`, `IN_PROGRESS`, `DONE`.
  - **Response (200 OK)**: Updated task details. *Verifies ownership of the task's parent project.*
* **DELETE `/api/tasks/{id}`**: Deletes a specific task.
  - **Headers**: `Authorization: Bearer <token>`
  - **Response (204 No Content)**. *Verifies ownership of the task's parent project.*

---

## Input Validation and Error Responses

- **Input Validation**: All requests are strictly validated using Pydantic. If input is missing required fields or has invalid formats, the API automatically intercepts and returns a `400 Bad Request` status code (instead of default 422) with a details list.
- **Security & Authorization**: Missing, malformed, or expired token requests return `401 Unauthorized`. Attempting to access resources owned by other users returns `403 Forbidden`.
- **Database Integrity**: Duplicate registration emails or foreign key violations return `400 Bad Request` with sanitized error messages.
