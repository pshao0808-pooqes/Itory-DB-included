"""
[파일 설명: 사용자 제작 영상 관리 라우터]

이 파일은 사용자가 생성 완료한 최종 영상(User Created Video) 목록을 조회하고 관리하는 API 라우터입니다.
주요 기능:
1. 내 영상 목록 조회 (GET /my-videos):
   - 사용자가 만든 모든 동화 영상 목록을 반환합니다.
2. 영상 상세 조회:
   - 특정 영상의 상세 정보를 조회합니다.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from schemas.user_created_video import (
    UserCreatedVideoCreate,
    UserCreatedVideoUpdate,
    UserCreatedVideoResponse
)
from repositories.user_created_video_repo import user_created_video_repo
from utils.id_gen import generate_id

router = APIRouter(prefix="/user-created-videos", tags=["UserCreatedVideos"])


# ---------------------------
# 1) 생성
# ---------------------------
@router.post("", response_model=UserCreatedVideoResponse)
def create_user_created_video(
    data: UserCreatedVideoCreate,
    db: Session = Depends(get_db)
):
    ucv_id = generate_id("ucv_", 12)

    ucv = user_created_video_repo.create_user_created_video(
        db=db,
        id=ucv_id,
        user_id=data.user_id,
        title=data.title,
        description=data.description,
        video_url=data.video_url,
        thumbnail_url=data.thumbnail_url,
    )
    return ucv


# ---------------------------
# 2) 단일 조회
# ---------------------------
@router.get("/{ucv_id}", response_model=UserCreatedVideoResponse)
def get_user_created_video(ucv_id: str, db: Session = Depends(get_db)):
    ucv = user_created_video_repo.get_user_created_video(db, ucv_id)
    if not ucv:
        raise HTTPException(404, "Video not found")
    return ucv

@router.get("/user/{user_id}", response_model=list[UserCreatedVideoResponse])
def get_user_videos(user_id: str, db: Session = Depends(get_db)):
    videos = user_created_video_repo.get_videos_by_user(db, user_id)
    return videos

# ---------------------------
# 3) 수정(PATCH)
# ---------------------------
@router.patch("/{ucv_id}", response_model=UserCreatedVideoResponse)
def update_user_created_video(
    ucv_id: str,
    data: UserCreatedVideoUpdate,
    db: Session = Depends(get_db)
):
    updated = user_created_video_repo.update_user_created_video(
        db, ucv_id, data.dict(exclude_unset=True)
    )

    if not updated:
        raise HTTPException(404, "Video not found")

    return updated



# ---------------------------
# 4) 삭제
# ---------------------------
@router.delete("/{ucv_id}")
def delete_user_created_video(ucv_id: str, db: Session = Depends(get_db)):
    deleted = user_created_video_repo.delete_user_created_video(db, ucv_id)

    if not deleted:
        raise HTTPException(404, "Video not found")

    return {"deleted": True}

