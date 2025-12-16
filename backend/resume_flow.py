
import os
import sys

# 백엔드 디렉토리를 sys.path에 추가하여 모듈을 찾을 수 있게 합니다.
# 이렇게 해야 'orchestrator' 모듈을 import 할 수 있습니다.
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from orchestrator import Orchestrator

def main():
    """
    중단된 동화 생성 작업을 재개하는 스크립트입니다.
    기존에 생성된 상태 파일(state.json)을 읽어 진행 상황을 파악하고,
    이미 완료된 단계는 건너뛰고 나머지 단계를 실행합니다.
    """
    print("🚀 동화 생성 이어하기 (Resume Flow) 시작...")
    print(f"현재 작업 디렉토리 (CWD): {os.getcwd()}")
    
    # 설정 파일 경로를 지정합니다.
    # 루트 디렉토리에서 실행되므로 'backend/config/default_config.yaml' 경로를 사용합니다.
    config_path = "backend/config/default_config.yaml"
    if not os.path.exists(config_path):
        # 만약 backend 폴더 내부에서 실행된 경우를 대비한 예외 처리입니다.
        config_path = "config/default_config.yaml"
        
    print(f"사용하는 설정 파일: {config_path}")
    
    # 상태 파일(state.json)이 존재하는지 확인합니다.
    # 이 파일이 있어야 어디서부터 다시 시작할지 알 수 있습니다.
    state_path = "output/state.json"
    if os.path.exists(state_path):
        print(f"✅ 상태 파일 발견: {state_path}")
        with open(state_path, "r", encoding="utf-8") as f:
            # 파일 내용을 살짝 미리보기로 출력하여 확인합니다.
            print(f"   내용 미리보기: {f.read(100)}...")
    else:
        print(f"❌ 상태 파일을 찾을 수 없습니다: {state_path}")
        # 혹시 backend/output 경로에 있는지 한 번 더 확인합니다.
        alt_path = "backend/output/state.json"
        if os.path.exists(alt_path):
            print(f"⚠️ 대체 경로에서 상태 파일 발견: {alt_path}")

    # Orchestrator(지휘자)를 초기화하고 실행합니다.
    # Orchestrator 내부에서 state.json을 로드하여 자동으로 진행 상황을 복구합니다.
    orc = Orchestrator(config_path=config_path)
    
    # 전체 흐름 실행 (이미 완료된 단계는 건너뜁니다)
    orc.run()

if __name__ == "__main__":
    main()
