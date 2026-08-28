from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class UserInDB(BaseModel):
    model_config = {"from_attributes": True}
    id: str
    email: str
    username: str
    password_hash: str
    display_name: str
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    created_at: datetime
