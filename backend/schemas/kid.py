from pydantic import BaseModel
from datetime import date, datetime
from typing import Optional


# 요청용 (아이 생성)
class KidCreate(BaseModel):
    parent_id: str
    kid_name: str
    kid_birth_date: Optional[date] = None
    gender: Optional[str] = None
    avatar_url: Optional[str] = None
    interest_tags: Optional[list[str]] = []
    personality_tags: Optional[list[str]] = []
    style_preferences: Optional[dict] = {}


# 요청용 (아이 수정)
class KidUpdate(BaseModel):
    kid_name: Optional[str] = None
    kid_birth_date: Optional[date] = None
    gender: Optional[str] = None
    avatar_url: Optional[str] = None
    interest_tags: Optional[list[str]] = None
    personality_tags: Optional[list[str]] = None
    style_preferences: Optional[dict] = None


# 응답용
class KidResponse(BaseModel):
    id: str
    parent_id: str
    kid_name: str
    kid_birth_date: Optional[date]
    gender: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


class KidUpdate(BaseModel):
    kid_name: Optional[str] = None
    gender: Optional[str] = None
