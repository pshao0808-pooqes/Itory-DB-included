from pydantic import BaseModel
from datetime import datetime
from typing import Optional

# 요청용: Tale 생성
class TaleCreate(BaseModel):
    title: str
    description: Optional[str] = None
    thumbnail_url: Optional[str] = None
    act1_guide: Optional[dict] = {}



# 요청용: Tale 수정 (원하면 나중에 PATCH 용으로 사용)
class TaleUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None


# 응답용
class TaleResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
