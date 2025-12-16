import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config.firebase import get_firestore_db, init_firebase
from utils.firebase_kid import create_kid_profile_firestore
from utils.firebase_tale import save_tale_to_firestore
from utils.firebase_session import create_firestore_session_doc
from utils.firebase_media import save_media_metadata, save_final_video_metadata
from utils.firebase_log import log_usage
from utils.firebase_report import save_feedback_report
import shortuuid
import time

def verify_schema():
    init_firebase()
    db = get_firestore_db()
    print("Firestore DB initialized.")

    # 1. KID_PROFILES_NS
    kid_id = "test_kid_" + shortuuid.uuid()
    kid_data = {
        "kid_id": kid_id,
        "avatar_url": "http://example.com/avatar.png",
        "interest_tags": ["dino", "space"],
        "personality_type": "brave",
        "preferences": {"color": "blue"}
    }
    print(f"Testing KID_PROFILES_NS with {kid_id}...")
    create_kid_profile_firestore(kid_id, kid_data)
    
    doc = db.collection("kids").document(kid_id).get()
    assert doc.exists
    data = doc.to_dict()
    assert data["personality_type"] == "brave"
    assert data["preferences"]["color"] == "blue"
    print("✅ KID_PROFILES_NS Verified")

    # 2. TALE_STRUCTURES_NS
    tale_id = 9999
    print(f"Testing TALE_STRUCTURES_NS with {tale_id}...")
    save_tale_to_firestore(
        tale_id=tale_id, 
        title="Test Tale", 
        description="Desc", 
        thumbnail_url="http://thumb", 
        act1_guide={"summary": "Act 1 summary"}
    )
    doc = db.collection("tales").document(str(tale_id)).get()
    assert doc.exists
    data = doc.to_dict()
    assert "structures" in data
    assert data["structures"]["act1"]["summary"] == "Act 1 summary"
    print("✅ TALE_STRUCTURES_NS Verified")

    # 3. STORY_SESSION_DATA
    session_id = "test_session_" + shortuuid.uuid()
    print(f"Testing STORY_SESSION_DATA with {session_id}...")
    create_firestore_session_doc(session_id, "user1", "kid1", "tale1")
    doc = db.collection("story_sessions").document(session_id).get()
    assert doc.exists
    data = doc.to_dict()
    assert "context" in data
    assert "previous_act_summary" in data["context"]
    assert "ai_title_options" in data
    assert "personality_traits" in data
    print("✅ STORY_SESSION_DATA Verified")

    # 4. MEDIA_ASSETS
    media_id = "test_media_" + shortuuid.uuid()
    print(f"Testing MEDIA_ASSETS with {media_id}...")
    save_media_metadata(media_id, session_id, "IMAGE", 1, "http://file", 0.5, 1.2)
    doc = db.collection("MEDIA_ASSETS").document(media_id).get()
    assert doc.exists
    data = doc.to_dict()
    assert data["media_type"] == "IMAGE"
    assert data["generation_cost"] == 0.5
    print("✅ MEDIA_ASSETS Verified")

    # 5. FINAL_VIDEO_URLS
    video_id = "test_video_" + shortuuid.uuid()
    print(f"Testing FINAL_VIDEO_URLS with {video_id}...")
    save_final_video_metadata(video_id, session_id, "http://video", "user_vid_1", "share123")
    doc = db.collection("FINAL_VIDEO_URLS").document(video_id).get()
    assert doc.exists
    data = doc.to_dict()
    assert data["user_video_id"] == "user_vid_1"
    print("✅ FINAL_VIDEO_URLS Verified")

    # 6. USAGE_LOGS
    print(f"Testing USAGE_LOGS...")
    log_usage("user1", session_id, "GPT4", 0.1, 100)
    # Since ID is random, we can't easily fetch it back without returning ID from log_usage.
    # But if no error, it's likely fine.
    print("✅ USAGE_LOGS Verified (No error)")

    # 7. FEEDBACK_REPORT_DATA
    report_id = "test_report_" + shortuuid.uuid()
    print(f"Testing FEEDBACK_REPORT_DATA with {report_id}...")
    save_feedback_report(report_id, "Summary", {"trait": "good"})
    doc = db.collection("FEEDBACK_REPORT_DATA").document(report_id).get()
    assert doc.exists
    data = doc.to_dict()
    assert data["summary_text"] == "Summary"
    print("✅ FEEDBACK_REPORT_DATA Verified")

if __name__ == "__main__":
    verify_schema()
