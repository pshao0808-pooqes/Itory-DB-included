"""
[파일 설명: 최종 영상 레포지토리]

이 파일은 최종 생성된 영상(Final Video) 데이터의 DB 접근(CRUD)을 담당합니다.
주요 기능:
1. 영상 저장 (create_final_video):
   - 생성 완료된 영상 정보를 DB에 저장합니다.
2. 영상 조회:
   - ID 기반 조회 기능을 제공합니다.
"""

from sqlalchemy.orm import Session
from models.final_video import FinalVideo
from utils.id_gen import generate_id


def get_final_video(db: Session, video_id: str):
    return db.query(FinalVideo).filter(FinalVideo.id == video_id).first()


def get_final_by_session(db: Session, session_id: str):
    return db.query(FinalVideo).filter(FinalVideo.session_id == session_id).first()


def create_final_video(db: Session, data):
    video_id = generate_id()
    video = FinalVideo(id=video_id, **data)
    db.add(video)
    db.commit()
    db.refresh(video)
    return video
