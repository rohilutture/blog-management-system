from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def get_token(username: str, password: str) -> str:
    response = client.post(
        "/auth/login",
        data={"username": username, "password": password},
    )
    return response.json()["access_token"]


# ---------------------------------------------------------------------------
# GET /posts
# ---------------------------------------------------------------------------


def test_get_posts_requires_auth():
    """GET /posts without token returns 401 Unauthorized."""
    response = client.get("/posts")
    assert response.status_code == 401


def test_reader_can_view_posts():
    """Any authenticated user (reader) can view posts — 200 OK."""
    token = get_token("alice", "alice123")
    response = client.get(
        "/posts",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)


# ---------------------------------------------------------------------------
# POST /posts
# ---------------------------------------------------------------------------


def test_reader_cannot_create_post():
    """reader role gets 403 Forbidden when creating a post."""
    token = get_token("alice", "alice123")
    response = client.post(
        "/posts",
        json={"title": "Unauthorized Post", "content": "Should fail"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403


def test_writer_can_create_post():
    """writer role can create a post — 201 Created."""
    token = get_token("bob", "bob123")
    response = client.post(
        "/posts",
        json={"title": "Bob's New Post", "content": "Written by Bob"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Bob's New Post"
    assert data["author"] == "bob"


def test_moderator_can_create_post():
    """moderator role can also create a post — 201 Created."""
    token = get_token("carol", "carol123")
    response = client.post(
        "/posts",
        json={"title": "Carol's Post", "content": "Written by Carol"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 201
    assert response.json()["author"] == "carol"


# ---------------------------------------------------------------------------
# DELETE /posts/{id}
# ---------------------------------------------------------------------------


def test_writer_cannot_delete_post():
    """writer role gets 403 Forbidden when deleting a post."""
    token = get_token("bob", "bob123")
    response = client.delete(
        "/posts/1",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403


def test_reader_cannot_delete_post():
    """reader role gets 403 Forbidden when deleting a post."""
    token = get_token("alice", "alice123")
    response = client.delete(
        "/posts/1",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403


def test_moderator_can_delete_post():
    """moderator role can delete a post — 200 OK."""
    token = get_token("carol", "carol123")
    response = client.delete(
        "/posts/1",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "deleted_post" in data
    assert data["deleted_by"] == "carol"
