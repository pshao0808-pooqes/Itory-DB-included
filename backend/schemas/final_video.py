from pydantic import BaseModel
from datetime import datetime


class FinalVideoCreate(BaseModel):
    session_id: str
    duration_seconds: float
    resolution: str
    has_watermark: bool
    is_free_video: bool
    user_subscription_tier: str


class FinalVideoResponse(BaseModel):
    id: str
    session_id: str
    duration_seconds: float
    resolution: str
    has_watermark: bool
    is_free_video: bool
    user_subscription_tier: str
    created_at: datetime
    view_count: int

    class Config:
        from_attributes = True
