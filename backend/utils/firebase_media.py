from config.firebase import get_firestore_db
from firebase_admin import firestore
import time

def save_media_metadata(media_id: str, session_id: str, media_type: str, act_number: int, cdn_url: str, generation_cost: float = 0.0, generation_time: float = 0.0):
    """
    media_type: "IMAGE" | "VIDEO"
    Schema: MEDIA_ASSETS
    """
    db = get_firestore_db()
    db.collection("MEDIA_ASSETS").document(media_id).set({
        "id": media_id,
        "session_id": session_id,
        "media_type": media_type,
        "act_number": act_number,
        "file_url": cdn_url,
        "generation_cost": generation_cost,
        "generation_time": generation_time,
        "created_at": firestore.SERVER_TIMESTAMP
    })

def save_final_video_metadata(video_id: str, session_id: str, final_url: str, user_video_id: str = None, share_code: str = None):
    """
    Schema: FINAL_VIDEO_URLS
    """
    db = get_firestore_db()
    db.collection("FINAL_VIDEO_URLS").document(video_id).set({
        "final_video_id": video_id,
        "session_id": session_id,
        "video_url": final_url,
        "user_video_id": user_video_id,
        "share_code": share_code,
        "created_at": firestore.SERVER_TIMESTAMP
    })
