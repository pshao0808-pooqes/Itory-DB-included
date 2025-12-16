from database import SessionLocal
from sqlalchemy import text

try:
    db = SessionLocal()
    db.execute(text("SELECT 1"))
    print("✅ MySQL Connection Successful!")
    db.close()
except Exception as e:
    print(f"❌ MySQL Connection Failed: {e}")
