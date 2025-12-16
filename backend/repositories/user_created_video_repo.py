"""
[파일 설명: 사용자 제작 영상 레포지토리]

이 파일은 사용자가 제작한 영상(User Created Video) 데이터의 DB 접근(CRUD)을 담당합니다.
주요 기능:
1. 영상 저장 (create_video):
   - 사용자별 생성된 영상 정보를 저장합니다.
2. 영상 조회 (get_videos_by_user):
   - 특정 사용자의 영상 목록을 조회합니다.
"""

from sqlalchemy.orm import Session
from models.user_created_video import UserCreatedVideo

class UserCreatedVideoRepository:

    def create_user_created_video(self, db: Session, ucv: UserCreatedVideo):
        db.add(ucv)
        db.commit()
        db.refresh(ucv)
        return ucv

    def get_user_created_video(self, db: Session, ucv_id: str):
        return db.query(UserCreatedVideo).filter(UserCreatedVideo.id == ucv_id).first()

    def get_videos_by_user(self, db: Session, user_id: str):
        return db.query(UserCreatedVideo).filter(UserCreatedVideo.user_id == user_id).all()

    def update_user_created_video(self, db: Session, ucv_id: str, update_data: dict):
        video = db.query(UserCreatedVideo).filter(UserCreatedVideo.id == ucv_id).first()
        if not video:
            return None
        for key, value in update_data.items():
            setattr(video, key, value)
        db.commit()
        db.refresh(video)
        return video

    def delete_user_created_video(self, db: Session, ucv_id: str):
        video = db.query(UserCreatedVideo).filter(UserCreatedVideo.id == ucv_id).first()
        if not video:
            return False
        db.delete(video)
        db.commit()
        return True


# 싱글톤 인스턴스 생성
user_created_video_repo = UserCreatedVideoRepository()
