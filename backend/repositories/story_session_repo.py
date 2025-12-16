"""
[파일 설명: 스토리 세션 레포지토리]

이 파일은 스토리 세션(Story Session) 데이터의 DB 접근(CRUD)을 담당합니다.
주요 기능:
1. 세션 생성 (create_session):
   - 새로운 스토리 세션을 DB에 저장합니다.
2. 세션 조회 (get_session):
   - 세션 ID로 세션 정보를 조회합니다.
"""

from sqlalchemy.orm import Session
from models.story_session import StorySession
from utils.id_gen import generate_id


def get_session(db: Session, session_id: str):
    return db.query(StorySession).filter(StorySession.id == session_id).first()


def create_session(db: Session, data):
    session_id = generate_id()
    session = StorySession(id=session_id, **data)
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def update_session(db: Session, session_id: str, updates: dict):
    session = get_session(db, session_id)
    if not session:
        return None

    for key, value in updates.items():
        setattr(session, key, value)

    db.commit()
    db.refresh(session)
    return session
