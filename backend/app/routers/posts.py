from fastapi import APIRouter, Depends, HTTPException
from bson import ObjectId
from datetime import datetime, timezone
from app.db.mongo import get_posts_col
from app.core.deps import get_current_user
from app.schemas.post import CreatePostRequest, PostResponse

router = APIRouter()

@router.post("", response_model=PostResponse)
async def create_post(request: CreatePostRequest, current_user: dict = Depends(get_current_user)):
    if not request.text or not request.text.strip():
        raise HTTPException(status_code=400, detail="Post text cannot be empty")

    posts = get_posts_col()
    post_doc = {
        "author_id": ObjectId(current_user["id"]),
        "text": request.text.strip(),
        "created_at": datetime.now(timezone.utc)
    }

    result = await posts.insert_one(post_doc)
    return PostResponse(
        id=str(result.inserted_id),
        author_id=current_user["id"],
        author_username=current_user["username"],
        author_display_name=current_user["display_name"],
        author_avatar_url=current_user.get("avatar_url"),
        text=request.text.strip(),
        created_at=post_doc["created_at"]
    )

@router.delete("/{post_id}")
async def delete_post(post_id: str, current_user: dict = Depends(get_current_user)):
    posts = get_posts_col()

    try:
        post = await posts.find_one({"_id": ObjectId(post_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid post ID")

    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    if str(post["author_id"]) != current_user["id"]:
        raise HTTPException(status_code=403, detail="Not authorized to delete this post")

    await posts.delete_one({"_id": ObjectId(post_id)})
    return {"message": "Post deleted"}
