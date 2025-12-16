"""
[파일 설명: 영상 생성 흐름 검증 스크립트]

이 파일은 영상 생성 서비스의 전체 흐름(End-to-End)을 검증하기 위해 작성된 테스트 스크립트입니다.
다음과 같은 과정을 자동으로 수행하여 시스템이 정상적으로 동작하는지 확인합니다:

1. 사전 데이터 준비: 테스트에 필요한 사용자, 아이, 동화 데이터를 생성합니다.
2. 세션 생성: 새로운 스토리 세션을 생성하고 1막 생성을 시작합니다.
3. 단계별 진행 (1막 ~ 5막):
   - 각 단계(Stage)의 생성이 완료될 때까지 대기합니다.
   - 생성이 완료되면 테스트용 선택지를 자동으로 제출하여 다음 단계로 넘어갑니다.
4. 최종 검증: 5막까지 완료된 후, 최종 영상이 정상적으로 생성되었는지 확인합니다.

※ 주의: 이 파일은 개발 및 검증 단계에서만 사용되며, 실제 서비스 운영에는 필요하지 않습니다. 
검증이 완료되면 삭제하셔도 좋습니다.
"""

import requests
import time
import json
import sys

# 윈도우 콘솔 인코딩 문제 해결을 위한 설정
sys.stdout.reconfigure(encoding='utf-8')

# API 기본 URL 설정 (로컬 서버)
BASE_URL = "http://localhost:8000/api"

def create_prerequisites():
    """
    테스트에 필요한 기본 데이터(사용자, 아이, 동화)를 생성합니다.
    이미 존재하면 생성하지 않고 넘어갑니다.
    """
    print("\n[0] 사전 데이터 생성 중... (Creating Prerequisites)")
    
    # 1. 사용자 생성 (User)
    user_id = "test_user_123"
    try:
        # 사용자 등록 API 호출
        requests.post(f"{BASE_URL}/users", json={
            "uid": user_id,
            "email": "test@example.com",
            "name": "Test User"
        })
        print(f"✅ 사용자 확인 완료: {user_id}")
    except Exception as e:
        print(f"⚠️ 사용자 생성 경고 (이미 존재할 수 있음): {e}")

    # 2. 아이 프로필 생성 (Kid)
    kid_id = "test_kid_123"
    try:
        # 아이 등록 API 호출
        requests.post(f"{BASE_URL}/kids", json={
            "id": kid_id, 
            "user_id": user_id,
            "name": "Test Kid",
            "birth_date": "2020-01-01",
            "gender": "male"
        })
        print(f"✅ 아이 프로필 확인 완료: {kid_id}")
    except Exception as e:
        print(f"⚠️ 아이 프로필 생성 경고: {e}")

    # 3. 동화 정보 생성 (Tale)
    tale_id = "test_tale_123"
    try:
        # 동화 등록 API 호출
        requests.post(f"{BASE_URL}/tales", json={
            "id": tale_id,
            "title": "Test Tale",
            "category": "fantasy"
        })
        print(f"✅ 동화 정보 확인 완료: {tale_id}")
    except Exception as e:
        print(f"⚠️ 동화 정보 생성 경고: {e}")

    return user_id, kid_id, tale_id

def create_session(user_id, kid_id, tale_id):
    """
    새로운 스토리 세션을 생성합니다.
    세션이 생성되면 1막 생성이 자동으로 시작됩니다.
    """
    print("\n[1] 세션 생성 중... (Creating Session)")
    url = f"{BASE_URL}/sessions"
    payload = {
        "user_id": user_id,
        "kid_id": kid_id,
        "tale_id": tale_id,
        "selected_style": "watercolor" # 화풍 선택
    }
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status() # 오류 발생 시 예외 처리
        session = response.json()
        print(f"✅ 세션 생성 성공: {session['id']}")
        return session['id']
    except Exception as e:
        print(f"❌ 세션 생성 실패: {e}")
        if 'response' in locals():
            print(response.text)
        return None

def check_status(session_id):
    """
    현재 세션의 상태를 조회합니다.
    """
    url = f"{BASE_URL}/story/status/{session_id}"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return None

def wait_for_stage(session_id, target_stage):
    """
    특정 단계(target_stage)의 생성이 완료될 때까지 대기합니다.
    다음 단계의 선택지가 나오거나(1~4막), 최종 비디오가 나오면(5막) 완료로 간주합니다.
    """
    print(f"⏳ {target_stage}막 생성 완료 대기 중... (Waiting for Stage {target_stage})")
    
    max_retries = 30 # 최대 대기 횟수 (30 * 2초 = 60초)
    for _ in range(max_retries):
        next_stage = target_stage + 1
        
        # 5막인 경우 최종 비디오 URL 확인
        if target_stage == 5:
             status = check_status(session_id)
             if status and status.get('video_url'):
                 print(f"🎉 5막 완료! 최종 비디오 생성됨: {status['video_url']}")
                 return True
        else:
            # 1~4막인 경우 다음 단계 선택지(Options)가 생성되었는지 확인
            url = f"{BASE_URL}/story/options/{session_id}/{next_stage}"
            try:
                response = requests.get(url)
                if response.status_code == 200:
                    data = response.json()
                    # 선택지가 존재하면 해당 단계 생성 완료로 판단
                    if data.get('options') and len(data['options']) > 0:
                        print(f"✅ {target_stage}막 생성 완료. {next_stage}막 선택지 준비됨.")
                        return True
            except:
                pass
        
        time.sleep(2) # 2초 대기
    
    print(f"❌ {target_stage}막 대기 시간 초과 (Timeout)")
    return False

def submit_choice(session_id, stage_no):
    """
    사용자의 선택을 서버로 전송합니다.
    선택을 전송하면 다음 단계 생성이 트리거됩니다.
    """
    print(f"\n[2] {stage_no}막 선택지 제출 중... (Submitting Choice)")
    url = f"{BASE_URL}/story/select/{session_id}/{stage_no}"
    payload = {
        "choice": "1", # 첫 번째 옵션 선택 (테스트용)
        "text": "테스트 선택지입니다." 
    }
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        print(f"✅ {stage_no}막 선택 제출 완료")
        return True
    except Exception as e:
        print(f"❌ 선택 제출 실패: {e}")
        return False

def main():
    # 1. 사전 데이터 준비
    user_id, kid_id, tale_id = create_prerequisites()
    
    # 2. 세션 생성 (1막 자동 시작)
    session_id = create_session(user_id, kid_id, tale_id)
    if not session_id:
        return

    # 3. 1막 생성 대기
    if not wait_for_stage(session_id, 1): return

    # 4. 1막 선택 제출 -> 2막 생성 시작
    if not submit_choice(session_id, 1): return
    if not wait_for_stage(session_id, 2): return

    # 5. 2막 선택 제출 -> 3막 생성 시작
    if not submit_choice(session_id, 2): return
    if not wait_for_stage(session_id, 3): return

    # 6. 3막 선택 제출 -> 4막 생성 시작
    if not submit_choice(session_id, 3): return
    if not wait_for_stage(session_id, 4): return

    # 7. 4막 선택 제출 -> 5막 생성 시작 (최종 영상 포함)
    if not submit_choice(session_id, 4): return
    
    # 8. 5막 및 최종 영상 생성 대기
    if not wait_for_stage(session_id, 5): return

    print("\n✨ 전체 흐름 검증 성공! (Full Flow Verification Successful!)")

if __name__ == "__main__":
    main()
