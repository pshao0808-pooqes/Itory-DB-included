from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class UserCreatedVideoCreate(BaseModel):
    user_id: str
    title: str
    description: Optional[str] = None
    video_url: str
    thumbnail_url: Optional[str] = None

class UserCreatedVideoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None

class UserCreatedVideoResponse(BaseModel):
    id: str
    user_id: str
    title: str
    description: Optional[str]
    video_url: str
    thumbnail_url: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
