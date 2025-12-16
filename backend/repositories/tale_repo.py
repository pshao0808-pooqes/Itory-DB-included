"""
[파일 설명: 동화 콘텐츠 레포지토리]

이 파일은 동화(Tale) 데이터의 DB 접근(CRUD)을 담당합니다.
주요 기능:
1. 동화 생성 (create_tale):
   - 새로운 동화 콘텐츠를 DB에 저장합니다.
2. 동화 조회 (get_tale, get_all_tales):
   - ID 또는 전체 목록을 조회합니다.
"""

from models.tale import Tale
from sqlalchemy.orm import Session

class TaleRepository:

    def create_tale_no_commit(self, db: Session, title: str, description: str):
        tale = Tale(title=title, description=description)
        db.add(tale)
        return tale

    def get_tale(self, db: Session, tale_id: int):
        return db.query(Tale).filter(Tale.id == tale_id).first()

    def get_all(self, db: Session):
        return db.query(Tale).all()

tale_repo = TaleRepository()
