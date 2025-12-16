"""
[파일 설명: 비디오 리소스 관리 라우터]

이 파일은 생성된 비디오 파일이나 리소스에 대한 접근을 관리하는 API 라우터입니다.
주요 기능:
1. 비디오 스트리밍/다운로드 (GET /videos/{video_id}):
   - 특정 비디오 파일에 대한 접근을 제공합니다.
"""

from fastapi import APIRouter, UploadFile, File, HTTPException
from config.firebase import get_storage_bucket
import uuid

router = APIRouter(prefix="/videos", tags=["Videos"])

@router.post("/upload")
async def upload_video(file: UploadFile = File(...)):
    try:
        # Storage 버킷 가져오기
        bucket = get_storage_bucket()

        # 고유한 파일명 만들기
        file_extension = file.filename.split(".")[-1]
        blob_name = f"uploads/{uuid.uuid4()}.{file_extension}"

        blob = bucket.blob(blob_name)
        blob.upload_from_file(file.file, content_type=file.content_type)

        # 다운로드 URL 만들기
        blob.make_public()
        download_url = blob.public_url

        return {
            "message": "Upload successful",
            "file_name": blob_name,
            "download_url": download_url
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
