from pydantic import BaseModel
from typing import Optional

class UserProfile(BaseModel):
    id: str
    username: str
    display_name: str
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    post_count: int = 0
    friend_count: int = 0
    is_following: Optional[bool] = None

class UpdateUserRequest(BaseModel):
    display_name: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None

class UserPublic(BaseModel):
    id: str
    username: str
    display_name: str
    avatar_url: Optional[str] = None
    is_following: Optional[bool] = None
