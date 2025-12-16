from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from database import get_db
from models.story_session import StorySession
from utils.firebase_session import create_firestore_session_doc
import shortuuid

router = APIRouter(prefix="/sessions", tags=["StorySessions"])

from schemas.story_session import StorySessionCreate, StorySessionResponse

@router.post("", response_model=StorySessionResponse)
def create_session(data: StorySessionCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    session_id = "sess_" + shortuuid.ShortUUID().random(length=12)

    # 1. 사용자 존재 여부 확인 (FK 오류 방지)
    from models.user import User
    user = db.query(User).filter(User.uid == data.user_id).first()
    if not user:
        # 사용자가 없으면 400 Bad Request 반환 (또는 자동 생성 시도 가능)
        raise HTTPException(400, f"User not found: {data.user_id}")

    session = StorySession(
        id=session_id,
        user_id=data.user_id,
        kid_id=data.kid_id,
        tale_id=data.tale_id,

        # DB에 반드시 필요한 필드들
        selected_style=data.selected_style,
        session_status="started",
        current_act=1,
        analysis_status="pending",
        video_generated=False,
        video_generation_status="pending"
        
    )

    try:
        db.add(session)
        db.commit()
        db.refresh(session)

        try:
            create_firestore_session_doc(session_id, data.user_id, data.kid_id, data.tale_id)
        except Exception as e:
            print(f"⚠️ Firestore session doc creation failed: {e}")
            # Firestore 실패는 치명적이지 않다고 가정하거나, 필요시 처리
        
        # [NEW] 1막 생성 백그라운드 실행
        try:
            from services.orchestrator_service import orchestrator_service
            background_tasks.add_task(orchestrator_service.run_stage_background, session_id, 1)
        except ImportError as e:
             print(f"⚠️ Orchestrator Service Import Error: {e}")
             # 오케스트레이터가 없어도 세션은 생성됨
        except Exception as e:
             print(f"⚠️ Orchestrator Service Init Error: {e}")

        return session

    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"SESSION CREATION ERROR: {str(e)}")
        db.rollback()
        raise HTTPException(500, f"Failed to create session: {str(e)}")


@router.get("/{session_id}")
def get_session(session_id: str, db: Session = Depends(get_db)):
    session = db.query(StorySession).filter(StorySession.id == session_id).first()
    if not session:
        raise HTTPException(404, "Session not found")
    return session
