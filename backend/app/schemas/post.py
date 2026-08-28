from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class CreatePostRequest(BaseModel):
    type: str  # "text" or "image"
    text: Optional[str] = None
    image_url: Optional[str] = None
    cloudinary_public_id: Optional[str] = None
    caption: Optional[str] = None

class PostResponse(BaseModel):
    id: str
    author_id: str
    author_username: str
    author_display_name: str
    author_avatar_url: Optional[str] = None
    type: str
    text: Optional[str] = None
    caption: Optional[str] = None
    image_url: Optional[str] = None
    created_at: datetime
