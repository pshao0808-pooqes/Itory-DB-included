from database import SessionLocal
from sqlalchemy import text

kid_id = 'kid_aMVDtiDXLoW3'
tale_id = 'tale_001'

try:
    db = SessionLocal()
    
    # Check Kid
    kid = db.execute(text(f"SELECT * FROM kids WHERE id = '{kid_id}'")).fetchone()
    if kid:
        print(f"✅ Kid {kid_id} found in DB.")
    else:
        print(f"❌ Kid {kid_id} NOT found in DB.")

    # Check Tale
    tale = db.execute(text(f"SELECT * FROM tales WHERE id = '{tale_id}'")).fetchone()
    if tale:
        print(f"✅ Tale {tale_id} found in DB.")
    else:
        print(f"❌ Tale {tale_id} NOT found in DB.")

    db.close()
except Exception as e:
    print(f"❌ Database Error: {e}")
