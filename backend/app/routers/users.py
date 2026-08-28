from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from bson import ObjectId
from app.db.mongo import get_users_col, get_posts_col, get_friendships_col
from app.schemas.user import UserProfile, UpdateUserRequest
from app.schemas.post import PostResponse
from app.core.deps import get_current_user, serialize_doc, decode_access_token
from typing import List

router = APIRouter()
optional_security = HTTPBearer(auto_error=False)

async def get_optional_current_user(credentials: HTTPAuthorizationCredentials = Depends(optional_security)) -> dict | None:
    if credentials:
        try:
            payload = decode_access_token(credentials.credentials)
            user_id = payload.get("sub")
            if user_id:
                users = get_users_col()
                user = await users.find_one({"_id": ObjectId(user_id)})
                if user:
                    return serialize_doc(user)
        except Exception:
            pass
    return None

@router.get("/{username}", response_model=UserProfile)
async def get_user_profile(username: str, current_user: dict | None = Depends(get_optional_current_user)):
    users = get_users_col()
    posts = get_posts_col()
    friendships = get_friendships_col()
    
    user = await users.find_one({"username": username.lower()})
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        
    user = serialize_doc(user)
    
    post_count = await posts.count_documents({"author_id": ObjectId(user["id"])})
    
    following_cursor = friendships.find({"follower_id": ObjectId(user["id"])})
    following_ids = {str(doc["following_id"]) async for doc in following_cursor}
    
    followers_cursor = friendships.find({"following_id": ObjectId(user["id"])})
    followers_ids = {str(doc["follower_id"]) async for doc in followers_cursor}
    
    friend_count = len(following_ids & followers_ids)
    
    is_following = None
    if current_user:
        if current_user["id"] != user["id"]:
            follow_doc = await friendships.find_one({
                "follower_id": ObjectId(current_user["id"]),
                "following_id": ObjectId(user["id"])
            })
            is_following = follow_doc is not None
            
    return UserProfile(
        id=user["id"],
        username=user["username"],
        display_name=user["display_name"],
        avatar_url=user.get("avatar_url"),
        bio=user.get("bio"),
        post_count=post_count,
        friend_count=friend_count,
        is_following=is_following
    )

@router.get("/{username}/friends")
async def get_user_friends(username: str, skip: int = 0, limit: int = 20):
    users = get_users_col()
    friendships = get_friendships_col()
    
    user = await users.find_one({"username": username.lower()})
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        
    user_id = ObjectId(str(user["_id"]))
    
    following_cursor = friendships.find({"follower_id": user_id})
    following_ids = {doc["following_id"] async for doc in following_cursor}
    
    followers_cursor = friendships.find({"following_id": user_id})
    followers_ids = {doc["follower_id"] async for doc in followers_cursor}
    
    mutual_ids = following_ids & followers_ids
    if not mutual_ids:
        return []
        
    friends_cursor = users.find({"_id": {"$in": list(mutual_ids)}}).skip(skip).limit(limit)
    friends = []
    async for friend in friends_cursor:
        friend = serialize_doc(friend)
        friends.append({
            "id": friend["id"],
            "username": friend["username"],
            "display_name": friend["display_name"],
            "avatar_url": friend.get("avatar_url")
        })
    return friends

@router.get("/{username}/posts", response_model=List[PostResponse])
async def get_user_posts(username: str, skip: int = 0, limit: int = 20):
    users = get_users_col()
    posts = get_posts_col()
    
    user = await users.find_one({"username": username.lower()})
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        
    user = serialize_doc(user)
    
    posts_cursor = posts.find({"author_id": ObjectId(user["id"])}).sort("created_at", -1).skip(skip).limit(limit)
    result_posts = []
    
    async for post in posts_cursor:
        post = serialize_doc(post)
        result_posts.append(
            PostResponse(
                id=post["id"],
                author_id=user["id"],
                author_username=user["username"],
                author_display_name=user["display_name"],
                author_avatar_url=user.get("avatar_url"),
                type=post["type"],
                text=post.get("text"),
                caption=post.get("caption"),
                image_url=post.get("image_url"),
                created_at=post["created_at"]
            )
        )
    return result_posts

@router.patch("/me")
async def update_me(request: UpdateUserRequest, current_user: dict = Depends(get_current_user)):
    users = get_users_col()
    
    update_data = {k: v for k, v in request.model_dump().items() if v is not None}
    
    if not update_data:
        return current_user
        
    await users.update_one(
        {"_id": ObjectId(current_user["id"])},
        {"$set": update_data}
    )
    
    updated_user = await users.find_one({"_id": ObjectId(current_user["id"])})
    return serialize_doc(updated_user)
