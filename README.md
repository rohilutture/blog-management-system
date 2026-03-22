# Blog Management System — FastAPI JWT Auth & RBAC

## Overview

A FastAPI application demonstrating:
- **JWT-based authentication** via `POST /auth/login`
- **Role-based authorization** (reader, writer, moderator)
- **MySQL** user storage with hashed passwords (bcrypt)
- **Ruff** linting + **pre-commit** hooks
- **pytest** test suite (13 tests, 100% pass)

---

## Roles & Permissions

| Role      | View Posts | Create Posts | Delete Posts |
|-----------|:----------:|:------------:|:------------:|
| reader    | ✅         | ❌            | ❌            |
| writer    | ✅         | ✅            | ❌            |
| moderator | ✅         | ✅            | ✅            |

---

## Demo Users

| Username | Password  | Role      |
|----------|-----------|-----------|
| alice    | alice123  | reader    |
| bob      | bob123    | writer    |
| carol    | carol123  | moderator |

---

## Project Structure

```
blog_mgmt/
├── app/
│   ├── core/
│   │   ├── config.py          # Settings from .env
│   │   ├── dependencies.py    # JWT decode + require_roles()
│   │   └── security.py        # bcrypt hash/verify + JWT sign
│   ├── db/
│   │   └── database.py        # MySQL + in-memory fallback
│   ├── models/
│   │   ├── post.py
│   │   └── user.py
│   ├── routers/
│   │   ├── auth.py            # POST /auth/login
│   │   ├── posts.py           # GET/POST/DELETE /posts
│   │   └── users.py           # GET /users/me
│   ├── schemas/
│   │   ├── auth.py
│   │   ├── post.py
│   │   └── user.py
│   └── main.py
├── tests/
│   ├── test_auth.py
│   └── test_posts.py
├── .env
├── .gitignore
├── .pre-commit-config.yaml
├── pyproject.toml
├── requirements.txt
└── lint_demo.py               # Linting demo file
```

---

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure environment
Edit `.env`:
```env
SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

DB_HOST=localhost
DB_PORT=3306
DB_NAME=blog_db
DB_USER=root
DB_PASSWORD=yourpassword
```

### 3. MySQL setup (optional)
```sql
CREATE DATABASE blog_db;
```
The app auto-creates tables and seeds demo users on first start.
If MySQL is unreachable, the app falls back to an in-memory database.

### 4. Run the server
```bash
uvicorn app.main:app --reload
```
Visit `http://localhost:8000/docs` for the interactive Swagger UI.

---

## API Endpoints

| Method | Path            | Auth Required | Roles Allowed            |
|--------|-----------------|:-------------:|--------------------------|
| POST   | /auth/login     | No            | —                        |
| GET    | /users/me       | Yes           | any                      |
| GET    | /posts          | Yes           | any                      |
| POST   | /posts          | Yes           | writer, moderator        |
| DELETE | /posts/{id}     | Yes           | moderator only           |

---

## HTTP Status Codes

| Code | Meaning                                          |
|------|--------------------------------------------------|
| 200  | Successful authenticated request                 |
| 201  | Post created successfully                        |
| 401  | No token / invalid login / expired token         |
| 403  | Valid token but insufficient role                |
| 404  | Post not found (DELETE with bad id)              |

---

## Running Tests

```bash
pytest tests/ -v
```

Expected output: **13 passed**

---

## Linting

```bash
# Check for issues
ruff check app/ tests/

# Auto-fix issues
ruff check --fix app/ tests/

# Format code
ruff format app/ tests/
```

### Pre-commit Hook Setup
```bash
pre-commit install
# Now ruff runs automatically on every git commit
```

### Linting Demo

The file `lint_demo.py` shows the before/after of linting fixes:

**Before (errors):**
```python
import os
import sys
import json   

x=1
y =2
def  bad_function( a,b ):
    result=a+b
    return result
```

**After `ruff check --fix` + `ruff format`:**
```python
x = 1
y = 2


def bad_function(a, b):
    result = a + b
    return result
```

Errors caught and fixed:
- `I001` — unsorted imports
- `F401` — unused imports (`os`, `sys`, `json`)
- `E` — spacing and formatting violations
