import sys
import os
import time

# Backend 경로 추가
sys.path.append(os.path.join(os.getcwd(), "backend"))

from services.orchestrator_service import orchestrator_service

def verify_stage_generation():
    print("🧪 Testing Stage 1 Generation...")
    
    # Mock Session ID
    session_id = "test_session_123"
    
    # 1막 생성 (비동기 함수지만 여기서는 동기적으로 호출 테스트)
    # run_stage_background는 async 함수이므로 asyncio.run 사용 필요
    import asyncio
    
    async def run_test():
        await orchestrator_service.run_stage_background(session_id, 1)
        
    asyncio.run(run_test())
    
    # 파일 생성 확인
    expected_file = "output/stages/stage_1_image_1.png" # 현재는 고정 경로
    if os.path.exists(expected_file):
        print(f"✅ Stage 1 Image Created: {expected_file}")
    else:
        print(f"❌ Stage 1 Image NOT Created: {expected_file}")

if __name__ == "__main__":
    verify_stage_generation()
