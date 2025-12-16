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

print("🔍 Listing recent sessions...")
# Note: Firestore doesn't strictly support ordering by creation time unless we have a timestamp field and an index.
# We'll fetch all (assuming not too many for dev) and sort in python, or just show the last few.
docs = db.collection("story_sessions").stream()

sessions = []
for doc in docs:
    data = doc.to_dict()
    sessions.append(data)

# Sort by some heuristic if timestamp is missing, or just print all if small count
print(f"Found {len(sessions)} sessions. Showing last 5:")

# Try to find a timestamp or just show them
for s in sessions[-5:]:
    print("--------------------------------------------------")
    print(f"Session ID: {s.get('session_id')}")
    print(f"Status: {s.get('status')}")
    print(f"Current Stage: {s.get('current_stage')}")
    print(f"Error: {s.get('error')}")
    print(f"Video URL: {s.get('video_url')}")
