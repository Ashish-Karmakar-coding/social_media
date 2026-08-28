from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class PostInDB(BaseModel):
    model_config = {"from_attributes": True}
    id: str
    author_id: str
    type: str
    text: Optional[str] = None
    caption: Optional[str] = None
    image_url: Optional[str] = None
    cloudinary_public_id: Optional[str] = None
    created_at: datetime
