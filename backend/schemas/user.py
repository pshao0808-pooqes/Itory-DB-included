from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

# 요청용
class UserCreate(BaseModel):
    uid: str   # Firebase Auth에서 받은 uid
    email: EmailStr
    name: str
    user_type: str = "parent"



class UserUpdate(BaseModel):
    name: Optional[str] = None
    accept_feedback_email: Optional[bool] = None
    subscription_tier: Optional[str] = None


# 응답용
class UserResponse(BaseModel):
    uid: str
    email: str
    name: str
    user_type: str
    subscription_tier: str
    free_trial_used: bool
    subscription_end_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
