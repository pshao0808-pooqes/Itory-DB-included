"""
[파일 설명: 사용자 레포지토리]

이 파일은 사용자(User) 데이터의 DB 접근(CRUD)을 담당합니다.
주요 기능:
1. 사용자 생성 (create_user):
   - 새로운 사용자를 DB에 저장합니다.
2. 사용자 조회 (get_user, get_user_by_email):
   - ID 또는 이메일로 사용자를 조회합니다.
"""

from sqlalchemy.orm import Session
from models.user import User


def get_user_by_uid(db: Session, uid: str):
    return db.query(User).filter(User.uid == uid).first()


def create_user(db: Session, uid: str, email: str, name: str):
    user = User(
        uid=uid,
        email=email,
        name=name,
        user_type="parent",
        subscription_tier="BASIC",
        free_trial_used=False,
        accept_feedback_email=False,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def update_user(db: Session, uid: str, updates: dict):
    user = get_user_by_uid(db, uid)
    if not user:
        return None

    for key, value in updates.items():
        setattr(user, key, value)

    db.commit()
    db.refresh(user)
    return user


def delete_user(db: Session, uid: str):
    user = get_user_by_uid(db, uid)
    if not user:
        return False

    db.delete(user)
    db.commit()
    return True
