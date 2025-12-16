from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel
from typing import List, Optional
from config.firebase import get_firestore_db
from datetime import datetime

router = APIRouter(prefix="/story", tags=["Story"])

# 요청/응답 모델 정의
class StoryOption(BaseModel):
    id: str
    icon: str
    title: str
    desc: str

class StoryOptionsResponse(BaseModel):
    options: List[str]

class StoryStatusResponse(BaseModel):
    status: str
    progress: int
    video_url: Optional[str] = None
    final_video_url: Optional[str] = None
    story_text: Optional[str] = None
    error: Optional[str] = None

class UserSelection(BaseModel):
    choice: str
    text: str

@router.get("/status/{job_id}", response_model=StoryStatusResponse)
def get_story_status(job_id: str):
    """
    현재 스토리 생성 작업(job_id=session_id)의 상태를 조회합니다.
    Firestore의 sessions 컬렉션에서 해당 문서를 조회합니다.
    """
    try:
        db = get_firestore_db()
        if not db:
            raise HTTPException(status_code=503, detail="Firestore not initialized")

        doc_ref = db.collection("story_sessions").document(job_id)
        doc = doc_ref.get()

        if not doc.exists:
            # 아직 생성되지 않았거나 찾을 수 없는 경우 초기 상태 반환
            return StoryStatusResponse(status="pending", progress=0)

        data = doc.to_dict()
        
        # Firestore 데이터 필드 매핑 (프론트엔드 기대값에 맞춤)
        # status: 'stage1_complete', 'complete', 'error', 'processing' 등
        status = data.get("status", "processing")
        progress = data.get("progress", 0)
        video_url = data.get("video_url")
        final_video_url = data.get("final_video_url")
        story_text = data.get("story_text")
        error = data.get("error")

        return StoryStatusResponse(
            status=status,
            progress=progress,
            video_url=video_url,
            final_video_url=final_video_url,
            story_text=story_text,
            error=error
        )

    except Exception as e:
        print(f"Error getting status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/options/{job_id}/{stage_no}", response_model=StoryOptionsResponse)
def get_story_options(job_id: str, stage_no: int):
    """
    다음 단계 진행을 위한 선택지를 반환합니다.
    Firestore에 저장된 생성된 옵션을 반환하거나, 없으면 기본값을 반환할 수 있습니다.
    """
    try:
        db = get_firestore_db()
        if not db:
             raise HTTPException(status_code=503, detail="Firestore not initialized")
             
        # Firestore에서 옵션 조회 로직 (예시)
        # 실제로는 AI가 생성한 옵션을 DB에 저장해두고 여기서 불러와야 함
        doc_ref = db.collection("story_sessions").document(job_id).collection("stages").document(str(stage_no))
        doc = doc_ref.get()
        
        if doc.exists:
            data = doc.to_dict()
            if "options" in data:
                return StoryOptionsResponse(options=data["options"])

        # 데이터가 없을 경우 더미 데이터 반환 (테스트용) 또는 빈 리스트
        # 프론트엔드에서 폴백 데이터가 있으므로 빈 리스트 반환해도 됨
        return StoryOptionsResponse(options=[])

    except Exception as e:
        print(f"Error getting options: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/select/{job_id}/{stage_no}")
def select_option(job_id: str, stage_no: int, selection: UserSelection, background_tasks: BackgroundTasks):
    """
    사용자의 선택을 저장하고 다음 단계 생성을 트리거합니다.
    """
    try:
        db = get_firestore_db()
        if not db:
            raise HTTPException(status_code=503, detail="Firestore not initialized")

        # 1. 선택 내용 저장
        doc_ref = db.collection("story_sessions").document(job_id)
        
        # 현재 단계 업데이트 및 선택 저장
        # stages 서브컬렉션 또는 메인 문서 배열에 저장
        stage_ref = doc_ref.collection("stages").document(str(stage_no))
        stage_ref.set({
            "selected_choice": selection.choice,
            "selected_text": selection.text,
            "timestamp": datetime.now()
        }, merge=True)

        # 2. 다음 단계 생성 트리거 (상태 업데이트)
        # 실제 AI 생성 로직은 백그라운드 워커가 처리한다고 가정하고 상태만 변경
        # 다음 단계가 있다면 'processing'으로 변경하여 프론트엔드가 로딩을 보여주게 함
        
        # 예: 1단계 선택 완료 -> 1단계 생성 시작 (수정됨: 다음 단계가 아니라 현재 선택된 단계를 생성해야 함)
        target_stage = stage_no
        
        # 메인 문서 상태 업데이트
        doc_ref.update({
            "current_stage": target_stage,
            "status": "processing", # 생성 중
            "progress": 0
        })
        
        # [NEW] 선택된 막 생성 백그라운드 실행
        from services.orchestrator_service import orchestrator_service
        background_tasks.add_task(orchestrator_service.run_stage_background, job_id, target_stage, selection.text)

        return {"message": "Selection saved", "next_stage": target_stage}

    except Exception as e:
        print(f"Error saving selection: {e}")
        raise HTTPException(status_code=500, detail=str(e))
