from pydantic import BaseModel
from datetime import datetime

class FriendshipInDB(BaseModel):
    model_config = {"from_attributes": True}
    id: str
    follower_id: str
    following_id: str
    created_at: datetime
