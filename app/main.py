from fastapi import FastAPI

from app.routers import auth, posts, users

app = FastAPI(
    title="Blog Management System - JWT Authentication & Authorization",
    version="1.0.0",
    description="FastAPI blog system with JWT auth, role-based authorization, "
    "MySQL storage, Ruff linting, and pre-commit hooks.",
)


@app.get("/")
def root():
    return {
        "message": "Blog Management System API is running",
        "docs": "/docs",
        "roles": ["reader", "writer", "moderator"],
    }


app.include_router(auth.router)
app.include_router(users.router)
app.include_router(posts.router)
