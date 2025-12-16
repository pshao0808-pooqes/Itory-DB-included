from config.firebase import get_firestore_db

def create_kid_profile_firestore(kid_id: str, data: dict):
    print(f"[DEBUG] create_kid_profile_firestore called for {kid_id} with data: {data}")
    try:
        db = get_firestore_db()
        # Ensure data fields match the requested schema
        # Mapping: personality_tags -> personality_type, style_preferences -> preferences
        # This mapping should ideally happen in the router, but we can enforce/clean here if needed.
        # For now, we assume 'data' passed from router is already structured correctly or we just save what we get.
        # But to be safe and debug, let's print the collection ref.
        doc_ref = db.collection("kids").document(kid_id)
        doc_ref.set(data)
        print(f"[DEBUG] Successfully wrote to Firestore: kids/{kid_id}")
    except Exception as e:
        print(f"[ERROR] Failed to write to Firestore kids/{kid_id}: {e}")
        raise e


def update_kid_profile_firestore(kid_id: str, updates: dict):
    print(f"[DEBUG] update_kid_profile_firestore called for {kid_id} with updates: {updates}")
    try:
        db = get_firestore_db()
        db.collection("kids").document(kid_id).update(updates)
        print(f"[DEBUG] Successfully updated Firestore: kids/{kid_id}")
    except Exception as e:
        print(f"[ERROR] Failed to update Firestore kids/{kid_id}: {e}")
        raise e

