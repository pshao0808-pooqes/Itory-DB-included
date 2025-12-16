# utils/firebase_session.py
from config.firebase import get_firestore_db

def create_firestore_session_doc(session_id: str, user_id: str, kid_id: str, tale_id: str):
    db = get_firestore_db()
    if not db:
        raise Exception("Firestore DB not initialized")
    # Schema: STORY_SESSION_DATA
    # session_id: string
    # context: { previous_act_summary, memory_tokens }
    # ai_title_options: [string]
    # ai_tag_options: [string]
    # personality_traits: { ... }
    
    db.collection("story_sessions").document(session_id).set({
        "session_id": session_id,
        "user_id": user_id,
        "kid_id": kid_id,
        "tale_id": tale_id,
        "context": {
            "previous_act_summary": "",
            "memory_tokens": ""
        },
        "ai_title_options": [],
        "ai_tag_options": [],
        "personality_traits": {},
        # Keep current_act for state tracking if needed, though not in snippet
        "current_act": 1
    })

def update_firestore_session(session_id: str, updates: dict):
    """
    Firestore 세션 문서를 업데이트합니다.
    """
    db = get_firestore_db()
    if not db:
        print("⚠️ Firestore DB not initialized (update skipped)")
        return

    try:
        doc_ref = db.collection("story_sessions").document(session_id)
        doc_ref.update(updates)
        print(f"✅ Firestore session updated: {session_id} -> {updates.keys()}")
    except Exception as e:
        print(f"❌ Failed to update Firestore session: {e}")
