"""
[파일 설명: 사용자 제작 영상 모델]

이 파일은 사용자가 제작한 영상(User Created Video)의 데이터베이스 테이블 구조(Schema)를 정의합니다.
주요 필드:
- id: 영상 고유 ID
- user_id: 사용자 ID
- video_url: 영상 URL
- title: 영상 제목
- created_at: 생성 일시
"""

from sqlalchemy import Column, String, TIMESTAMP
from sqlalchemy.sql import func
from database import Base

class UserCreatedVideo(Base):
    __tablename__ = "user_created_videos"

    id = Column(String(50), primary_key=True)
    user_id = Column(String(50), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(String(500), nullable=True)
    video_url = Column(String(255), nullable=True)
    thumbnail_url = Column(String(255), nullable=True)
    final_video_id = Column(String(50), nullable=True)

    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
