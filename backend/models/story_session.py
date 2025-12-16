"""
[파일 설명: 스토리 세션 모델]

이 파일은 스토리 세션(Story Session)의 데이터베이스 테이블 구조(Schema)를 정의합니다.
주요 필드:
- id: 세션 고유 ID
- user_id: 사용자 ID
- kid_id: 아이 ID
- tale_id: 선택된 동화 ID
- current_act: 현재 진행 중인 막(Act) 번호
- status: 세션 상태 (진행 중, 완료 등)
"""

from sqlalchemy import Column, String, Integer, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from database import Base

class StorySession(Base):
    __tablename__ = "story_sessions"

    id = Column(String(20), primary_key=True)

    user_id = Column(String(28), ForeignKey("users.uid"), nullable=False)
    kid_id = Column(String(20), ForeignKey("kids.id"), nullable=False)
    tale_id = Column(String(20), ForeignKey("tales.id"), nullable=False)

    selected_style = Column(String(50), nullable=False)
    session_status = Column(String(20), nullable=False)
    current_act = Column(Integer, nullable=False)
    analysis_status = Column(String(20), nullable=False)
    video_generated = Column(Boolean, nullable=False, default=False)
    video_generation_status = Column(String(20))

    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now())
    completed_at = Column(DateTime, nullable=True)
