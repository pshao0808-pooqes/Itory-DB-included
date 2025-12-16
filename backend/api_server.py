import os

# [Mac/DNS 이슈 해결] gRPC 설정 (반드시 다른 import보다 먼저 실행)
os.environ["GRPC_DNS_RESOLVER"] = "native"
os.environ["GRPC_IPV6_LOOPBACK_AVAILABLE"] = "0"

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# 1) Load env
load_dotenv()

# 2) DB
from database import Base, engine

# 3) Models (테이블 자동 생성 위해 반드시 import)
from models import user, kid, tale, final_video, story_session, user_created_video

# 4) Firebase 초기화
from config.firebase import init_firebase

# Firebase 초기화 시도 (에러 발생 시 로그 출력하고 계속 진행)
try:
    init_firebase()
except Exception as e:
    print(f"⚠️ Firebase 초기화 실패: {e}")

# 5) FastAPI App
app = FastAPI(title="동화 서비스 API")

# CORS 설정
origins = [
    "http://localhost:5173",  # Vite 기본 포트
    "http://127.0.0.1:5173",
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 6) Create DB tables
# 주의: 실제 운영 환경에서는 Alembic 사용 권장
Base.metadata.create_all(bind=engine)

# 7) Routers
from fastapi import Request
from fastapi.responses import JSONResponse

# 전역 예외 핸들러
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    print(f"🔥 Global Exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"message": f"Internal Server Error: {str(exc)}"},
    )

# 7) Routers
from routers import users, kids, test_firestore, videos, tales, sessions, user_created_videos, story

# 모든 라우터를 /api 접두사와 함께 등록
app.include_router(users.router, prefix="/api")
app.include_router(kids.router, prefix="/api")
app.include_router(test_firestore.router, prefix="/api")
app.include_router(videos.router, prefix="/api")
app.include_router(tales.router, prefix="/api")
app.include_router(sessions.router, prefix="/api")
app.include_router(user_created_videos.router, prefix="/api")
app.include_router(story.router, prefix="/api")

@app.get("/")
def read_root():
    return {"message": "Welcome to Itory API"}
