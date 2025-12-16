# database.py

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# ---------------------
# MySQL DB 연결 설정
# ---------------------
DB_USER = "root"
DB_PASSWORD = "1234"
DB_HOST = "localhost"
DB_PORT = "3306"
DB_NAME = "itory"

DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# ---------------------
# SQLAlchemy 설정
# ---------------------
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    echo=False  # True로 하면 SQL 로그 출력됨
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# ---------------------
# 의존성 주입 함수 (FastAPI에서 DB 세션 제공)
# ---------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
