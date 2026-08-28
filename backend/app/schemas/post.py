from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class CreatePostRequest(BaseModel):
    text: str  # text-only posts

class PostResponse(BaseModel):
    id: str
    author_id: str
    author_username: str
    author_display_name: str
    author_avatar_url: Optional[str] = None
    text: str
    created_at: datetime
