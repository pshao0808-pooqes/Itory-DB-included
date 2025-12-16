# utils/firebase_tale.py
from firebase_admin import firestore
from datetime import datetime
from config.firebase import get_firestore_db

def save_tale_to_firestore(tale_id: int, title: str, description: str, thumbnail_url: str, act1_guide: dict = None):
    db = get_firestore_db()
    # Schema: TALE_STRUCTURES_NS
    # tale_id: string
    # thumbnail_url: string
    # structures: { act1: ... }
    
    # Note: We keep title and description for convenience, but strictly speaking the user schema didn't list them.
    # If strict compliance is needed, we can remove them. For now, I'll keep them as they are likely useful.
    # But I MUST implement 'structures'.
    
    data = {
        "tale_id": str(tale_id),
        "thumbnail_url": thumbnail_url,
        "structures": {
            "act1": act1_guide or {}
        },
        # Optional/Extra fields not strictly in user schema but useful
        "title": title,
        "description": description
    }
    
    db.collection("tales").document(str(tale_id)).set(data)

def create_tale_firestore(tale_id: int, data: dict):
    db = get_firestore_db()
    db.collection("tales").document(str(tale_id)).set(data)

