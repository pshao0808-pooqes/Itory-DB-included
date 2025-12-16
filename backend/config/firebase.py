# config/firebase.py
import os
import firebase_admin
from firebase_admin import credentials, firestore, storage
from dotenv import load_dotenv

load_dotenv()

# [Mac/DNS 이슈 해결] gRPC DNS 리졸버를 native로 변경
os.environ["GRPC_DNS_RESOLVER"] = "native"

firebase_app = None
firestore_db = None
storage_bucket = None

def init_firebase():
    global firebase_app, firestore_db, storage_bucket

    cred_path = os.getenv("FIREBASE_CREDENTIALS")
    bucket_name = os.getenv("FIREBASE_STORAGE_BUCKET")

    if not cred_path:
        raise Exception("FIREBASE_CREDENTIALS 환경변수가 없습니다.")
    if not bucket_name:
        raise Exception("FIREBASE_STORAGE_BUCKET 환경변수가 없습니다.")

    # 경로 보정 로직 추가
    if not os.path.exists(cred_path):
        # 1. 현재 작업 디렉토리 기준 backend/config 확인
        alt_path_1 = os.path.join("backend", cred_path)
        # 2. 절대 경로로 변환하여 상위 디렉토리 탐색 (backend 폴더 내부에서 실행된 경우 고려)
        current_dir = os.path.dirname(os.path.abspath(__file__)) # backend/config
        backend_dir = os.path.dirname(current_dir) # backend
        alt_path_2 = os.path.join(backend_dir, "config", os.path.basename(cred_path))
        
        if os.path.exists(alt_path_1):
            cred_path = alt_path_1
            print(f"⚠️ Firebase 자격 증명 경로 보정됨: {cred_path}")
        elif os.path.exists(alt_path_2):
            cred_path = alt_path_2
            print(f"⚠️ Firebase 자격 증명 경로 보정됨: {cred_path}")
        else:
            # 마지막 시도: 파일명만 가지고 현재 디렉토리(config) 확인
            alt_path_3 = os.path.join(current_dir, os.path.basename(cred_path))
            if os.path.exists(alt_path_3):
                cred_path = alt_path_3
                print(f"⚠️ Firebase 자격 증명 경로 보정됨: {cred_path}")

    if not os.path.exists(cred_path):
         raise FileNotFoundError(f"Firebase 자격 증명 파일을 찾을 수 없습니다: {cred_path}")

    cred = credentials.Certificate(cred_path)
    firebase_app = firebase_admin.initialize_app(cred, {
        "storageBucket": bucket_name
    })

    firestore_db = firestore.client()
    storage_bucket = storage.bucket()
    print("🔥 Firebase 초기화 완료")


def get_firestore_db():
    return firestore_db

def get_storage_bucket():
    return storage_bucket
