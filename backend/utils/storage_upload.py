from config.firebase import get_storage_bucket
import time

def upload_file_to_storage(file, destination_path):
    """
    file: UploadFile 객체 (FastAPI)
    destination_path: 'kids/파일이름.png' 같은 경로
    """

    bucket = get_storage_bucket()
    blob = bucket.blob(destination_path)

    blob.upload_from_file(file.file, content_type=file.content_type)

    # 공개 URL 만들기 (Firebase Storage 기본 URL 규칙)
    return blob.public_url


def upload_local_file_to_storage(local_path: str, destination_path: str):
    """
    로컬 파일을 Storage에 업로드
    """
    bucket = get_storage_bucket()
    blob = bucket.blob(destination_path)
    
    # MIME 타입 추론
    mime_type = "application/octet-stream"
    if local_path.endswith(".png"):
        mime_type = "image/png"
    elif local_path.endswith(".jpg") or local_path.endswith(".jpeg"):
        mime_type = "image/jpeg"
    elif local_path.endswith(".mp4"):
        mime_type = "video/mp4"
    elif local_path.endswith(".mp3"):
        mime_type = "audio/mpeg"

    blob.upload_from_filename(local_path, content_type=mime_type)
    
    # make_public()은 레거시 방식일 수 있으나, 간단히 공개 URL 생성
    # blob.make_public() 
    # return blob.public_url
    
    # v4 signed url or public url
    # 여기서는 public access가 허용된 버킷이라 가정하고 직접 URL 구성하거나 make_public 사용
    # 하지만 firebase-admin에서는 make_public()이 잘 동작함.
    try:
        blob.make_public()
        return blob.public_url
    except:
        # 실패 시 signed url (100년)
        return blob.generate_signed_url(expiration=3153600000)
