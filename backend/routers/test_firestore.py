"""
[파일 설명: Firestore 연결 테스트 라우터]

이 파일은 Firestore 데이터베이스 연결 상태를 확인하기 위한 테스트용 API 라우터입니다.
개발 및 디버깅 목적으로 사용됩니다.
"""

from fastapi import APIRouter
from config.firebase import get_firestore_db

router = APIRouter(prefix="/test", tags=["Test Firestore"])

@router.post("/firestore")
def test_firestore():
    db = get_firestore_db()
    db.collection("TEST_COLLECTION").document("test_doc").set({
        "message": "hello_firestore",
        "status": "ok"
    })
    
    return {"success": True, "message": "Firestore test document created!"}
