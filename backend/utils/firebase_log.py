from config.firebase import get_firestore_db
from firebase_admin import firestore
import shortuuid

def log_usage(user_id: str, session_id: str, service_type: str, cost_amount: float, tokens_used: int = 0):
    """
    Schema: USAGE_LOGS
    """
    db = get_firestore_db()
    log_id = shortuuid.uuid()
    
    db.collection("USAGE_LOGS").document(log_id).set({
        "id": log_id,
        "user_id": user_id,
        "session_id": session_id,
        "timestamp": firestore.SERVER_TIMESTAMP,
        "service_type": service_type,
        "tokens_used": tokens_used,
        "cost_amount": cost_amount
    })
