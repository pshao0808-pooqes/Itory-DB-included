"""
[파일 설명: 사용자 모델]

이 파일은 사용자(User)의 데이터베이스 테이블 구조(Schema)를 정의합니다.
주요 필드:
- uid: Firebase UID (Primary Key)
- email: 이메일 주소
- name: 사용자 이름
- subscription_tier: 구독 등급 (free, premium 등)
- created_at: 가입 일시
"""

from sqlalchemy import Column, String, Boolean, DateTime
from sqlalchemy.sql import func
from database import Base

class User(Base):
    __tablename__ = "users"

    uid = Column(String(28), primary_key=True)
    email = Column(String(255), nullable=False, unique=True)
    name = Column(String(100), nullable=False)
    user_type = Column(String(10), nullable=False)
    accept_feedback_email = Column(Boolean, nullable=False, default=False)
    subscription_tier = Column(String(10), nullable=False)
    free_trial_used = Column(Boolean, nullable=False, default=False)
    subscription_end_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now())
