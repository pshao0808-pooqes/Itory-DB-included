from config.firebase import get_firestore_db
from firebase_admin import firestore

def create_user_firestore(uid: str, data: dict):
    db = get_firestore_db()
    # serverTimestamp를 사용하여 생성 시각 기록
    data["created_at"] = firestore.SERVER_TIMESTAMP
    db.collection("users").document(uid).set(data)
