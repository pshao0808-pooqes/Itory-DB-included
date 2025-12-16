import os
import sys
import asyncio
import uuid

# [Mac/DNS 이슈 해결] gRPC 설정
os.environ["GRPC_DNS_RESOLVER"] = "native"
os.environ["GRPC_IPV6_LOOPBACK_AVAILABLE"] = "0"

# 프로젝트 루트 경로 추가
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config.firebase import init_firebase, get_firestore_db
from services.orchestrator_service import orchestrator_service
from utils.firebase_session import create_firestore_session_doc

async def test_flow():
    print("🚀 Testing Orchestrator Service Flow...")
    
    # 1. Firebase 초기화
    try:
        init_firebase()
        print("✅ Firebase Initialized")
    except Exception as e:
        print(f"❌ Firebase Init Failed: {e}")
        return

    # 2. 테스트 세션 생성
    session_id = f"test_sess_{uuid.uuid4().hex[:8]}"
    print(f"📝 Creating test session: {session_id}")
    
    db = get_firestore_db()  # [FIX] db 초기화 추가
    
    try:
        create_firestore_session_doc(session_id, "test_user", "test_kid", "test_tale")
        print("✅ Firestore Session Created")
    except Exception as e:
        print(f"❌ Firestore Session Creation Failed: {e}")
        return

    # 3. 백그라운드 작업 실행 (Stage 1 ~ 5)
    for stage_no in range(1, 6):
        print(f"\n🎬 Running Stage {stage_no} Background Task...")
        try:
            # 이전 단계 완료 대기 (실제로는 API 호출 시점이 다르지만 여기선 순차 실행)
            selected_text = None
            if stage_no > 1:
                # 이전 스테이지 스토리 가져오기 (테스트용 가짜 선택)
                selected_text = "테스트용 선택 텍스트입니다."
            
            await orchestrator_service.run_stage_background(session_id, stage_no, selected_text)
            print(f"✅ Stage {stage_no} Completed")
            
            # 결과 확인
            doc = db.collection("story_sessions").document(session_id).get()
            if doc.exists:
                data = doc.to_dict()
                status = data.get('status')
                print(f"   📄 Status: {status}")
                if stage_no < 5 and status != f"stage{stage_no}_complete":
                    print(f"   ❌ Stage {stage_no} failed! Status: {status}")
                    break
                elif stage_no == 5 and status != "complete":
                    print(f"   ❌ Stage 5 failed! Status: {status}")
                    break
            else:
                print("   ❌ Document disappeared!")
                break
                
        except Exception as e:
            print(f"🔥 Stage {stage_no} Exception: {e}")
            import traceback
            traceback.print_exc()
            break

    print("\n🏁 Full Flow Test Finished")

if __name__ == "__main__":
    asyncio.run(test_flow())
