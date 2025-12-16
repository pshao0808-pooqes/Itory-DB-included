from config.firebase import get_firestore_db
from firebase_admin import firestore

def save_feedback_report(report_id: str, summary_text: str, analysis_details: dict, personality_change: dict = None, video_url: str = None):
    """
    Schema: FEEDBACK_REPORT_DATA
    """
    db = get_firestore_db()
    
    db.collection("FEEDBACK_REPORT_DATA").document(report_id).set({
        "report_id": report_id,
        "summary_text": summary_text,
        "analysis_details": analysis_details or {},
        "personality_change": personality_change or {},
        "video_url": video_url
    })
