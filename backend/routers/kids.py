from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db

from schemas.kid import KidCreate, KidUpdate, KidResponse
from repositories import kid_repo
from utils.firebase_kid import create_kid_profile_firestore, update_kid_profile_firestore
from schemas import kid as schemas

router = APIRouter(prefix="/kids", tags=["Kids"])


@router.post("", response_model=KidResponse)
def create_kid(data: KidCreate, db: Session = Depends(get_db)):
    # 1) SQL에 저장
    kid = kid_repo.create_kid(
        db,
        parent_id=data.parent_id,
        kid_name=data.kid_name,
        kid_birth_date=data.kid_birth_date,
        gender=data.gender
    )

    # 2) Firestore에 저장할 기본 데이터
    # Schema: KID_PROFILES_NS
    # personality_tags -> personality_type (List[str] -> str conversion if needed, or just rename if input allows)
    # The user schema says "personality_type": "string". But input is list[str].
    # We'll join the list or take the first one, or maybe the user input should change?
    # For now, let's join them if it's a list, or just pass as is if the schema allows flexibility.
    # User said "personality_type": "string".
    
    p_type = ""
    if data.personality_tags:
        p_type = ", ".join(data.personality_tags) # Simple join for now

    firestore_data = {
        "kid_id": kid.id,
        "avatar_url": data.avatar_url,
        "interest_tags": data.interest_tags or [],
        "personality_type": p_type, # Renamed from personality_tags
        "preferences": data.style_preferences or {} # Renamed from style_preferences
    }

    # 3) Firestore 저장 (실패 시 SQL 롤백)
    try:
        print(f"[DEBUG] Attempting to save kid to Firestore: {firestore_data}")
        create_kid_profile_firestore(kid.id, firestore_data)
    except Exception as e:
        # Firestore 저장 실패 시 SQL 데이터 삭제 (롤백)
        print(f"[ERROR] Firestore save failed, rolling back SQL: {e}")
        kid_repo.delete_kid(db, kid.id)
        raise HTTPException(status_code=500, detail=f"Failed to create kid profile in Firestore. Rolled back SQL data. Error: {e}")

    return kid



@router.get("/{kid_id}", response_model=KidResponse)
def get_kid(kid_id: str, db: Session = Depends(get_db)):
    kid = kid_repo.get_kid(db, kid_id)
    if not kid:
        raise HTTPException(404, "Kid not found")
    return kid


@router.get("/parent/{parent_id}", response_model=list[KidResponse])
def get_kids_by_parent(parent_id: str, db: Session = Depends(get_db)):
    return kid_repo.get_kids_by_parent(db, parent_id)


@router.get("/user/{user_id}", response_model=list[KidResponse])
def get_kids_by_user(user_id: str, db: Session = Depends(get_db)):
    """
    사용자(부모) ID로 자녀 목록 조회
    (프론트엔드 호환성을 위해 추가)
    """
    return kid_repo.get_kids_by_parent(db, user_id)


@router.patch("/{kid_id}", response_model=KidResponse)
def update_kid(kid_id: str, data: KidUpdate, db: Session = Depends(get_db)):
    updated = kid_repo.update_kid(db, kid_id, data.dict(exclude_unset=True))
    if not updated:
        raise HTTPException(404, "Kid not found")

    # Firestore 업데이트
    try:
        # Pydantic 모델에서 설정된 값만 추출 (exclude_unset=True)
        updates = data.dict(exclude_unset=True)
        # SQL 전용 필드나 불필요한 필드가 있다면 제거해야 함 (여기서는 스키마가 거의 일치하므로 그대로 사용)
        # 단, kid_name, kid_birth_date, gender 등은 SQL에도 있고 Firestore에도 있을 수 있음.
        # Firestore 스키마에 맞춰서 필터링하는 것이 안전함.
        
        firestore_updates = {}
        if data.avatar_url is not None: firestore_updates["avatar_url"] = data.avatar_url
        if data.interest_tags is not None: firestore_updates["interest_tags"] = data.interest_tags
        if data.personality_tags is not None:
            # Convert list to string for personality_type
            firestore_updates["personality_type"] = ", ".join(data.personality_tags)
        if data.style_preferences is not None: firestore_updates["preferences"] = data.style_preferences
        # 기본 정보도 동기화 원하면 추가
        if data.kid_name is not None: firestore_updates["name"] = data.kid_name
        if data.kid_birth_date is not None: firestore_updates["birth_date"] = str(data.kid_birth_date)
        if data.gender is not None: firestore_updates["gender"] = data.gender

        if firestore_updates:
            update_kid_profile_firestore(kid_id, firestore_updates)
            
    except Exception as e:
        print(f"Failed to update Firestore kid profile: {e}")
        # SQL은 성공했으므로 에러를 던지지 않거나, 경고만 로그

    return updated


@router.delete("/{kid_id}")
def delete_kid(kid_id: str, db: Session = Depends(get_db)):
    ok = kid_repo.delete_kid(db, kid_id)
    if not ok:
        raise HTTPException(404, "Kid not found")
    return {"deleted": True}


