from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class StorySessionCreate(BaseModel):
    user_id: str
    kid_id: str
    tale_id: str
    selected_style: str


class StorySessionUpdate(BaseModel):
    session_status: Optional[str] = None
    current_act: Optional[int] = None
    analysis_status: Optional[str] = None
    video_generated: Optional[bool] = None
    video_generation_status: Optional[str] = None


class StorySessionResponse(BaseModel):
    id: str
    user_id: str
    kid_id: str
    tale_id: str
    selected_style: str
    session_status: str
    current_act: int
    analysis_status: str
    video_generated: bool
    video_generation_status: Optional[str]
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True
