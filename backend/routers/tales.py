# routers/tales.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from schemas.tale import TaleCreate, TaleResponse
from repositories.tale_repo import tale_repo
from utils.firebase_tale import save_tale_to_firestore

router = APIRouter(prefix="/tales", tags=["Tales"])

@router.post("", response_model=TaleResponse)
def create_tale(data: TaleCreate, db: Session = Depends(get_db)):

    try:
        # 1) SQL 저장 (아직 commit 안 함)
        tale = tale_repo.create_tale_no_commit(
            db=db,
            title=data.title,
            description=data.description
        )

        db.flush()  # PK 확보 (id)
        db.refresh(tale)

        # 2) Firestore 저장
        try:
            save_tale_to_firestore(
                tale_id=tale.id,
                title=tale.title,
                description=tale.description,
                thumbnail_url=data.thumbnail_url,
                act1_guide=data.act1_guide
            )
        except Exception as e:
            db.rollback()
            raise HTTPException(500, f"Failed to save Tale to Firestore: {str(e)}")

        # 3) Firestore 성공 → SQL commit
        db.commit()

        return tale

    except Exception as e:
        db.rollback()
        raise HTTPException(500, f"Failed to create Tale: {str(e)}")


@router.get("/{tale_id}", response_model=TaleResponse)
def get_tale(tale_id: int, db: Session = Depends(get_db)):
    tale = tale_repo.get_tale(db, tale_id)
    if not tale:
        raise HTTPException(404, "Tale not found")
    return tale


@router.get("", response_model=list[TaleResponse])
def list_tales(db: Session = Depends(get_db)):
    return tale_repo.get_all(db)
