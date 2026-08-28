from fastapi import APIRouter, Depends, HTTPException, status
from bson import ObjectId
from pymongo.errors import DuplicateKeyError
from datetime import datetime, timezone
from app.db.mongo import get_users_col, get_friendships_col
from app.core.deps import get_current_user, serialize_doc

router = APIRouter()

@router.post("/{username}/follow")
async def follow_user(username: str, current_user: dict = Depends(get_current_user)):
    users = get_users_col()
    friendships = get_friendships_col()
    
    target_user = await users.find_one({"username": username.lower()})
    if not target_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        
    target_user = serialize_doc(target_user)
    
    if current_user["id"] == target_user["id"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot follow yourself")
        
    try:
        await friendships.insert_one({
            "follower_id": ObjectId(current_user["id"]),
            "following_id": ObjectId(target_user["id"]),
            "created_at": datetime.now(timezone.utc)
        })
    except DuplicateKeyError:
        return {"message": f"Following {username}"}
        
    return {"message": f"Following {username}"}

@router.delete("/{username}/follow")
async def unfollow_user(username: str, current_user: dict = Depends(get_current_user)):
    users = get_users_col()
    friendships = get_friendships_col()
    
    target_user = await users.find_one({"username": username.lower()})
    if not target_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        
    target_user = serialize_doc(target_user)
    
    await friendships.delete_one({
        "follower_id": ObjectId(current_user["id"]),
        "following_id": ObjectId(target_user["id"])
    })
    
    return {"message": f"Unfollowed {username}"}

@router.get("/me")
async def get_my_friends(skip: int = 0, limit: int = 20, current_user: dict = Depends(get_current_user)):
    users = get_users_col()
    friendships = get_friendships_col()
    
    user_id = ObjectId(current_user["id"])
    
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
