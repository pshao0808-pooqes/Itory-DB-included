"""
[파일 설명: 동화 콘텐츠 모델]

이 파일은 동화(Tale) 콘텐츠의 데이터베이스 테이블 구조(Schema)를 정의합니다.
주요 필드:
- id: 동화 고유 ID
- title: 동화 제목
- category: 카테고리
- created_at: 등록 일시
"""

from sqlalchemy import Column, Integer, String, DateTime, Text
from datetime import datetime
from database import Base


class Tale(Base):
    __tablename__ = "tales"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)

    # 🔥 너가 추가해야 하는 컬럼
    description = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
