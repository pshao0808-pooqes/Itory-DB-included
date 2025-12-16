"""
[파일 설명: 아이 프로필 레포지토리]

이 파일은 아이(Kid) 프로필 데이터의 DB 접근(CRUD)을 담당합니다.
주요 기능:
1. 아이 프로필 생성 (create_kid):
   - 부모 ID와 연결된 새로운 아이 프로필을 생성합니다.
2. 아이 프로필 조회 (get_kid, get_kids_by_parent):
   - ID 또는 부모 ID를 기준으로 아이 프로필을 조회합니다.
3. 아이 프로필 수정/삭제:
   - 프로필 정보를 업데이트하거나 삭제합니다.
"""

from sqlalchemy.orm import Session
from models.kid import Kid
from datetime import datetime
import shortuuid


def generate_kid_id() -> str:
    return "kid_" + shortuuid.ShortUUID().random(length=12)


def create_kid(db: Session, parent_id: str, kid_name: str, kid_birth_date, gender: str):
    kid_id = "kid_" + shortuuid.uuid()[:12]

    kid = Kid(
        id=kid_id,
        parent_id=parent_id,
        kid_name=kid_name,
        kid_birth_date=kid_birth_date,
        gender=gender
    )

    db.add(kid)
    db.commit()
    db.refresh(kid)

    return kid


def get_kid(db: Session, kid_id: str):
    return db.query(Kid).filter(Kid.id == kid_id).first()


def get_kids_by_parent(db: Session, parent_id: str):
    return db.query(Kid).filter(Kid.parent_id == parent_id).all()


def update_kid(db: Session, kid_id: str, updates: dict):
    kid = get_kid(db, kid_id)
    if not kid:
        return None

    for key, value in updates.items():
        setattr(kid, key, value)

    kid.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(kid)
    return kid


def delete_kid(db: Session, kid_id: str):
    kid = get_kid(db, kid_id)
    if not kid:
        return False

    db.delete(kid)
    db.commit()
    return True
