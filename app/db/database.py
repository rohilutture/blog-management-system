"""
Database module.

Provides a MySQL connection when available, or falls back to an
in-memory fake database for local testing without MySQL.
"""

from __future__ import annotations

from app.core.config import settings
from app.core.security import get_password_hash

# ---------------------------------------------------------------------------
# In-memory fake database (used as fallback when MySQL is unavailable)
# ---------------------------------------------------------------------------

_fake_users: dict[str, dict] = {
    "alice": {
        "id": 1,
        "username": "alice",
        "hashed_password": get_password_hash("alice123"),
        "role": "reader",
    },
    "bob": {
        "id": 2,
        "username": "bob",
        "hashed_password": get_password_hash("bob123"),
        "role": "writer",
    },
    "carol": {
        "id": 3,
        "username": "carol",
        "hashed_password": get_password_hash("carol123"),
        "role": "moderator",
    },
}

_fake_posts: list[dict] = [
    {"id": 1, "title": "Hello World", "content": "First post!", "author": "bob"},
    {
        "id": 2,
        "title": "FastAPI Rocks",
        "content": "Great framework.",
        "author": "carol",
    },
]

_USE_FAKE_DB = False


def _try_mysql() -> bool:
    """Return True if MySQL is reachable, False otherwise."""
    try:
        import mysql.connector  # type: ignore

        conn = mysql.connector.connect(
            host=settings.DB_HOST,
            port=settings.DB_PORT,
            database=settings.DB_NAME,
            user=settings.DB_USER,
            password=settings.DB_PASSWORD,
            connection_timeout=3,
        )
        conn.close()
        return True
    except Exception:
        return False


def get_connection():
    """Return a live MySQL connection (raises if MySQL is unavailable)."""
    import mysql.connector  # type: ignore

    return mysql.connector.connect(
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        database=settings.DB_NAME,
        user=settings.DB_USER,
        password=settings.DB_PASSWORD,
    )


# ---------------------------------------------------------------------------
# Bootstrap: decide which backend to use
# ---------------------------------------------------------------------------

if _try_mysql():
    _USE_FAKE_DB = False
    # Ensure table exists
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                hashed_password VARCHAR(255) NOT NULL,
                role ENUM('reader','writer','moderator') NOT NULL DEFAULT 'reader'
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS posts (
                id INT AUTO_INCREMENT PRIMARY KEY,
                title VARCHAR(200) NOT NULL,
                content TEXT NOT NULL,
                author VARCHAR(50) NOT NULL
            )
            """
        )
        # Seed demo users if empty
        cur.execute("SELECT COUNT(*) FROM users")
        if cur.fetchone()[0] == 0:
            for u in _fake_users.values():
                cur.execute(
                    "INSERT INTO users "
                    "(username, hashed_password, role) VALUES (%s, %s, %s)",
                    (u["username"], u["hashed_password"], u["role"]),
                )
            conn.commit()
        # Seed demo posts if empty
        cur.execute("SELECT COUNT(*) FROM posts")
        if cur.fetchone()[0] == 0:
            for p in _fake_posts:
                cur.execute(
                    "INSERT INTO posts (title, content, author) VALUES (%s, %s, %s)",
                    (p["title"], p["content"], p["author"]),
                )
            conn.commit()
        cur.close()
        conn.close()
    except Exception:
        _USE_FAKE_DB = True
else:
    _USE_FAKE_DB = True


# ---------------------------------------------------------------------------
# Public helpers (work regardless of backend)
# ---------------------------------------------------------------------------


def get_user_by_username(username: str) -> dict | None:
    if _USE_FAKE_DB:
        return _fake_users.get(username)
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM users WHERE username = %s", (username,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row


def get_all_posts() -> list[dict]:
    if _USE_FAKE_DB:
        return list(_fake_posts)
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM posts")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def create_post(title: str, content: str, author: str) -> dict:
    if _USE_FAKE_DB:
        new_id = max((p["id"] for p in _fake_posts), default=0) + 1
        post = {"id": new_id, "title": title, "content": content, "author": author}
        _fake_posts.append(post)
        return post
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        "INSERT INTO posts (title, content, author) VALUES (%s, %s, %s)",
        (title, content, author),
    )
    conn.commit()
    post_id = cur.lastrowid
    cur.execute("SELECT * FROM posts WHERE id = %s", (post_id,))
    post = cur.fetchone()
    cur.close()
    conn.close()
    return post


def delete_post_by_id(post_id: int) -> dict | None:
    if _USE_FAKE_DB:
        for idx, p in enumerate(_fake_posts):
            if p["id"] == post_id:
                return _fake_posts.pop(idx)
        return None
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM posts WHERE id = %s", (post_id,))
    post = cur.fetchone()
    if post:
        cur.execute("DELETE FROM posts WHERE id = %s", (post_id,))
        conn.commit()
    cur.close()
    conn.close()
    return post
