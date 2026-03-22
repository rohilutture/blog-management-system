from fastapi import APIRouter, Depends, HTTPException, status

from app.core.dependencies import get_current_user, require_roles
from app.db.database import create_post, delete_post_by_id, get_all_posts
from app.models.user import UserInDB
from app.schemas.post import PostCreate, PostResponse

router = APIRouter(prefix="/posts", tags=["Posts"])


@router.get("", response_model=list[PostResponse])
def get_posts(current_user: UserInDB = Depends(get_current_user)):
    return get_all_posts()


@router.post(
    "",
    response_model=PostResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_new_post(
    post: PostCreate,
    current_user: UserInDB = Depends(require_roles(["writer", "moderator"])),
):
    return create_post(
        title=post.title,
        content=post.content,
        author=current_user.username,
    )


@router.delete("/{post_id}")
def delete_post(
    post_id: int,
    current_user: UserInDB = Depends(require_roles(["moderator"])),
):
    deleted = delete_post_by_id(post_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )
    return {
        "message": "Post deleted successfully",
        "deleted_post": deleted,
        "deleted_by": current_user.username,
    }
