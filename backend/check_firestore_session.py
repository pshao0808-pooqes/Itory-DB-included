import os

# [Mac/DNS 이슈 해결] gRPC 설정 (반드시 다른 import보다 먼저 실행)
os.environ["GRPC_DNS_RESOLVER"] = "native"
os.environ["GRPC_IPV6_LOOPBACK_AVAILABLE"] = "0"

import firebase_admin
from firebase_admin import credentials, firestore

# 1) 서비스 계정 키 경로
current_dir = os.path.dirname(os.path.abspath(__file__))
cred_path = os.path.join(current_dir, "config", "serviceAccountKey.json")

if not os.path.exists(cred_path):
    print(f"Error: Service account key not found at {cred_path}")
    exit(1)

cred = credentials.Certificate(cred_path)

# 2) Firebase 앱 초기화
if not firebase_admin._apps:
    firebase_admin.initialize_app(cred)

db = firestore.client()

session_id = "sess_Wo9HnqEpBRpP"

print(f"🔍 Checking Firestore session: {session_id}")
doc_ref = db.collection("story_sessions").document(session_id)
doc = doc_ref.get()

if doc.exists:
    print("✅ Document exists!")
    data = doc.to_dict()
    print("--------------------------------------------------")
    print(f"Status: {data.get('status')}")
    print(f"Progress: {data.get('progress')}")
    print(f"Video URL: {data.get('video_url')}")
    print(f"Story Text: {data.get('story_text')[:50]}..." if data.get('story_text') else "Story Text: None")
    print("--------------------------------------------------")
    print("Full Data Keys:", data.keys())
else:
    print("❌ Document does NOT exist!")
