import os
import sys

# [Mac/DNS 이슈 해결] gRPC 설정
os.environ["GRPC_DNS_RESOLVER"] = "native"
os.environ["GRPC_IPV6_LOOPBACK_AVAILABLE"] = "0"

# 프로젝트 루트 경로 추가
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from orchestrator import Orchestrator

def test_generation():
    print("🚀 Testing Video Generation Pipeline...")
    
    try:
        # Orchestrator 초기화
        orch = Orchestrator()
        print("✅ Orchestrator Initialized")
        
        # 1막 생성 테스트
        print("🎬 Generating Stage 1...")
        success = orch.generate_stage(1)
        
        if success:
            print("✅ Stage 1 Generation Successful!")
            print(f"📁 Video Path: {orch.file_mgr.get_stage_final_path(1)}")
        else:
            print("❌ Stage 1 Generation Failed")
            
    except Exception as e:
        print(f"🔥 Error during test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_generation()
