from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_login_success():
    """Valid credentials return 200 with a JWT token."""
    response = client.post(
        "/auth/login",
        data={"username": "alice", "password": "alice123"},
    )
    assert response.status_code == 200
    body = response.json()
    assert "access_token" in body
    assert body["token_type"] == "bearer"


def test_login_failure_wrong_password():
    """Wrong password returns 401 Unauthorized."""
    response = client.post(
        "/auth/login",
        data={"username": "alice", "password": "wrongpassword"},
    )
    assert response.status_code == 401


def test_login_failure_unknown_user():
    """Unknown user returns 401 Unauthorized."""
    response = client.post(
        "/auth/login",
        data={"username": "nobody", "password": "pass"},
    )
    assert response.status_code == 401


def test_users_me_requires_token():
    """GET /users/me without token returns 401 Unauthorized."""
    response = client.get("/users/me")
    assert response.status_code == 401


def test_users_me_with_valid_token():
    """GET /users/me with a valid token returns the current user."""
    login = client.post(
        "/auth/login",
        data={"username": "alice", "password": "alice123"},
    )
    token = login.json()["access_token"]
    response = client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json()["username"] == "alice"
    assert response.json()["role"] == "reader"
