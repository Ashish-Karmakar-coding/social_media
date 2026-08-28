from fastapi import APIRouter, Depends
from bson import ObjectId
from typing import List
from app.db.mongo import get_users_col, get_friendships_col
from app.core.deps import get_current_user, serialize_doc
from app.schemas.user import UserPublic

router = APIRouter()

@router.get("/search/users", response_model=List[UserPublic])
async def search_users(q: str = "", skip: int = 0, limit: int = 20, current_user: dict = Depends(get_current_user)):
    if not q or len(q) < 1:
        return []
        
    users = get_users_col()
    friendships = get_friendships_col()
    
    regex_query = {"$regex": q, "$options": "i"}
    query = {
        "$and": [
            {"$or": [{"username": regex_query}, {"display_name": regex_query}]},
            {"_id": {"$ne": ObjectId(current_user["id"])}}
        ]
    }
    
    users_cursor = users.find(query).skip(skip).limit(limit)
    
    results = []
    async for user in users_cursor:
        user = serialize_doc(user)
        
        # Check if current user follows them
        follow_doc = await friendships.find_one({
            "follower_id": ObjectId(current_user["id"]),
            "following_id": ObjectId(user["id"])
        })
        is_following = follow_doc is not None
        
        results.append(
            UserPublic(
                id=user["id"],
                username=user["username"],
                display_name=user["display_name"],
                avatar_url=user.get("avatar_url"),
                is_following=is_following
            )
        )
        
    return results
