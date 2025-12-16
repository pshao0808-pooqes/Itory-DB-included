"""
[파일 설명: 최종 영상 모델]

이 파일은 최종 생성된 영상(Final Video)의 데이터베이스 테이블 구조(Schema)를 정의합니다.
주요 필드:
- id: 영상 고유 ID
- session_id: 연결된 세션 ID
- video_url: 생성된 영상의 URL
- created_at: 생성 일시
"""

from sqlalchemy import Column, String, Float, Boolean, Integer, DateTime, ForeignKey
from sqlalchemy.sql import func
from database import Base

class FinalVideo(Base):
    __tablename__ = "final_videos"

    id = Column(String(20), primary_key=True)
    session_id = Column(String(20), ForeignKey("story_sessions.id"), unique=True, nullable=False)
    duration_seconds = Column(Float, nullable=False)
    resolution = Column(String(20), nullable=False)
    has_watermark = Column(Boolean, nullable=False)
    is_free_video = Column(Boolean, nullable=False)
    user_subscription_tier = Column(String(10), nullable=False)
    created_at = Column(DateTime, nullable=False, default=func.now())
    view_count = Column(Integer, nullable=False, default=0)
