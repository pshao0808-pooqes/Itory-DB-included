"""
[파일 설명: 아이 프로필 모델]

이 파일은 아이(Kid) 프로필의 데이터베이스 테이블 구조(Schema)를 정의합니다.
주요 필드:
- id: 아이 고유 ID
- parent_id: 부모(사용자) ID
- name: 아이 이름
- birth_date: 생년월일
- gender: 성별
"""

from sqlalchemy import Column, String, Integer, Date, DateTime, ForeignKey
from sqlalchemy.sql import func
from database import Base

class Kid(Base):
    __tablename__ = "kids"

    id = Column(String(20), primary_key=True)
    parent_id = Column(String(28), ForeignKey("users.uid"), nullable=False)
    kid_name = Column(String(100), nullable=False)
    kid_birth_date = Column(Date, nullable=False)
    videos_since_last_report = Column(Integer, nullable=False, default=0)
    gender = Column(String(10))
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now())
