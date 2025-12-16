# Itory DB 프로젝트

**Itory**는 AI를 활용하여 개인화된 애니메이션 스토리를 생성하는 인터랙티브 스토리텔링 플랫폼입니다. 이 프로젝트는 이야기 생성 로직과 미디어 처리를 담당하는 **Python(FastAPI) 백엔드**와 사용자 인터랙션 및 시각화를 담당하는 **React 프론트엔드**로 구성되어 있습니다.

---

## 📂 프로젝트 폴더 구조 (Folder Structure)

전체 프로젝트는 크게 백엔드와 프론트엔드로 나뉘어 있으며, 주요 디렉토리 구조는 다음과 같습니다.

```
itory_DB/
├── backend/                    # Python 기반 백엔드 서버 및 AI 처리 로직
│   ├── agents/                 # 각 역할을 수행하는 AI 에이전트 (시나리오, 삽화, 내레이션 등)
│   ├── config/                 # 환경 설정 및 인증 파일 (Firebase 키, DB 설정 등)
│   ├── managers/               # 비즈니스 로직 및 상태 관리 (StoryManager, ImageManager 등)
│   ├── models/                 # 데이터베이스 스키마 및 데이터 모델 (SQLAlchemy)
│   ├── routers/                # FastAPI 엔드포인트 라우터 정의
│   ├── utils/                  # 공통 유틸리티 함수 (이미지 처리, 로킹 등)
│   ├── output/                 # 생성된 결과물 (이미지, 동영상 등) 저장소
│   ├── main.py                 # 서버 실행 진입점 (FastAPI App)
│   ├── orchestrator.py         # 전체 스토리 생성 파이프라인 조율자
│   └── requirements.txt        # Backend 의존성 패키지 목록
│
├── frontend/                   # React 기반 웹 프론트엔드
│   ├── src/                    # UI 컴포넌트 및 클라이언트 로직
│   ├── public/                 # 정적 리소스 파일
│   ├── package.json            # Frontend 의존성 패키지 목록
│   └── vite.config.ts          # Vite 빌드 설정
│
└── verify_video_flow.py        # 비디오 생성 흐름 검증/테스트 스크립트
```

---

## 🛠 기술 스택 (Tech Stack)

### Backend (서버 및 AI)
- **Language**: Python 3.10
- **Web Framework**: FastAPI, Uvicorn
- **Database**: MySQL (SQLAlchemy ORM, Alembic 마이그레이션)
- **AI Models**: Google Gemini API (텍스트/멀티모달), ElevenLabs (TTS)
- **Media Processing**: MoviePy (영상 편집), OpenCV, Pillow (이미지 처리), Pydub (오디오)
- **Infrastructure**: Firebase Admin SDK (인증/스토리지)

### Frontend (클라이언트)
- **Framework**: React.js
- **Build Tool**: Vite
- **Language**: TypeScript
- **Styling**: CSS, TailwindCSS (선택적)

---

## 🚀 시작 가이드 (Getting Started)

이 프로젝트를 로컬 환경에서 실행하기 위한 단계별 가이드입니다.

### 사전 요구 사항 (Prerequisites)
- **Python** 3.10 이상
- **Node.js** 18 LTS 이상
- **MySQL** 데이터베이스 서버 설치 및 실행
- **FFmpeg** 설치 및 환경 변수(PATH) 등록 (동영상 렌더링 필수)
- **Google & ElevenLabs API Key**, **Firebase 서비스 키** 보유

---

### 1단계: 백엔드 설정 (Backend Setup)

1. **백엔드 폴더로 이동**
   ```bash
   cd backend
   ```

2. **가상 환경(Virtual Environment) 생성 및 활성화**
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # Mac/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **의존성 패키지 설치**
   ```bash
   pip install -r requirements.txt
   ```

4. **환경 변수 및 키 설정**
   - `backend/.env` 파일을 생성하고 아래 내용을 채워주세요.
     ```ini
     GOOGLE_API_KEY=your_google_api_key_here
     ELEVENLABS_API_KEY=your_elevenlabs_key_here
     DATABASE_URL=mysql+pymysql://user:password@localhost/itory_db
     ```
   - `backend/config/serviceAccountKey.json` 위치에 Firebase 서비스 키 파일을 넣어주세요.

5. **서버 실행**
   개발 모드(Hot Reload 지원)로 서버를 실행합니다.
   ```bash
   uvicorn api_server:app --reload
   ```
   또는 파이썬 스크립트로 직접 실행:
   ```bash
   python main.py
   ```

---

### 2단계: 프론트엔드 설정 (Frontend Setup)

1. **프론트엔드 폴더로 이동**
   ```bash
   cd frontend
   ```

2. **패키지 설치**
   ```bash
   npm install
   ```

3. **환경 변수 설정 (필요 시)**
   - `frontend/.env` 파일에 Firebase 클라이언트 SDK 설정 등을 추가합니다.

4. **개발 서버 실행**
   ```bash
   npm run dev
   ```
   브라우저에서 `http://localhost:5173` (기본 포트)으로 접속하여 확인합니다.

---

## ⚠️ 주의 사항
- 이 저장소에는 `.env` 파일과 `serviceAccountKey.json` 등 민감한 정보가 포함되어 있지 않습니다. 팀원에게 해당 파일들을 별도로 전달받아야 정상 작동합니다.
- 동영상 생성 시 `FFmpeg`가 시스템에 설치되어 있지 않으면 오류가 발생할 수 있습니다.
