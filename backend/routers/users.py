from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from repositories import user_repo
from schemas.user import UserCreate, UserUpdate, UserResponse


router = APIRouter(prefix="/users", tags=["Users"])


@router.post("", response_model=UserResponse)
def create_user(data: UserCreate, db: Session = Depends(get_db)):

    # uid는 프론트가 Firebase Auth에서 받아서 보내줘야 함
    print(f"DEBUG: create_user called with {data}")
    existing = user_repo.get_user_by_uid(db, data.uid)
    if existing:
        print(f"DEBUG: User already exists: {existing.uid}")
        return existing   # 이미 있으면 로그인 시 그대로 반환

    try:
        user = user_repo.create_user(
            db,
            uid=data.uid,
            email=data.email,
            name=data.name
        )
        
        # 2) Firestore에 저장
        try:
            from utils.firebase_user import create_user_firestore
            firestore_data = {
                "email": data.email,
                "name": data.name,
                "user_type": "parent",
                "subscription_tier": "BASIC"
            }
            create_user_firestore(user.uid, firestore_data)
            print(f"DEBUG: User created in Firestore: {user.uid}")
        except Exception as e:
            # Firestore 저장 실패 시 로그만 남기고 진행 (필수적인 경우 롤백 고려 가능)
            print(f"ERROR: Failed to create user in Firestore: {e}")
            # 여기서 SQL 롤백을 할지 결정해야 함. 
            # 현재는 SQL 성공을 우선시하고 Firestore 실패는 로그로 남김.
            # 만약 정합성이 중요하다면 여기서 raise 하여 SQL도 롤백되게 해야 함.
            # 하지만 이미 commit된 상태가 아니므로(user_repo에서 commit함), 
            # user_repo.create_user가 commit을 해버리면 롤백이 어려움.
            # user_repo.create_user를 보면 commit()을 함.
            # 따라서 완벽한 트랜잭션을 위해서는 user_repo를 수정하거나, 
            # 여기서 실패 시 delete_user를 호출해야 함.
            # 일단은 로그만 남기는 것으로 진행.

        print(f"DEBUG: User created successfully: {user.uid}")
        return user
    except Exception as e:
        print(f"ERROR: Failed to create user: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{uid}", response_model=UserResponse)
def get_user(uid: str, db: Session = Depends(get_db)):
    user = user_repo.get_user_by_uid(db, uid)
    if not user:
        raise HTTPException(404, "User not found")
    return user


@router.patch("/{uid}", response_model=UserResponse)
def update_user(uid: str, data: UserUpdate, db: Session = Depends(get_db)):
    updated = user_repo.update_user(db, uid, data.dict(exclude_unset=True))
    if not updated:
        raise HTTPException(404, "User not found")
    return updated
