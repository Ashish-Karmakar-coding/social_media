from fastapi import APIRouter, Depends
from bson import ObjectId
from typing import List
from app.db.mongo import get_posts_col, get_friendships_col, get_users_col
from app.core.deps import get_current_user, serialize_doc
from app.schemas.post import PostResponse

router = APIRouter()

@router.get("/feed", response_model=List[PostResponse])
async def get_feed(skip: int = 0, limit: int = 20, current_user: dict = Depends(get_current_user)):
    friendships = get_friendships_col()
    posts = get_posts_col()
    users = get_users_col()
    
    user_id_obj = ObjectId(current_user["id"])
    
    following_ids = []
    async for doc in friendships.find({"follower_id": user_id_obj}):
        following_ids.append(doc["following_id"])
        
    all_ids = following_ids + [user_id_obj]
    
    posts_cursor = posts.find({"author_id": {"$in": all_ids}}).sort("created_at", -1).skip(skip).limit(limit)
    
    result_posts = []
    # cache authors to avoid multiple queries
    author_cache = {}
    
    async for post in posts_cursor:
        post = serialize_doc(post)
        author_id = ObjectId(post["author_id"])
        
        if author_id not in author_cache:
            if author_id == user_id_obj:
                author_cache[author_id] = current_user
            else:
                author_doc = await users.find_one({"_id": author_id})
                if author_doc:
                    author_cache[author_id] = serialize_doc(author_doc)
                    
        author = author_cache.get(author_id)
        if not author:
            continue
            
        result_posts.append(
            PostResponse(
                id=post["id"],
                author_id=author["id"],
                author_username=author["username"],
                author_display_name=author["display_name"],
                author_avatar_url=author.get("avatar_url"),
                type=post["type"],
                text=post.get("text"),
                caption=post.get("caption"),
                image_url=post.get("image_url"),
                created_at=post["created_at"]
            )
        )
        
    return result_posts
