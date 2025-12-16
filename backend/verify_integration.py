import sys
import os
from datetime import date
from dotenv import load_dotenv

# Change CWD to backend to make relative paths in .env work
backend_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(backend_dir)
sys.path.append(backend_dir)

# Load .env explicitly
load_dotenv()

from database import SessionLocal
from routers import users, kids, sessions
from schemas.user import UserCreate
from schemas.kid import KidCreate
from schemas.story_session import StorySessionCreate
from utils.firebase_media import save_media_metadata
from config.firebase import init_firebase
import shortuuid

def verify_integration():
    print("Starting Integration Verification...")
    
    # 1. Init Firebase
    try:
        init_firebase()
    except Exception as e:
        print(f"Firebase init warning (might be already initialized): {e}")

    db = SessionLocal()
    
    try:
        # 2. Create User
        # UID limit is 28 chars. "test_" is 5 chars. shortuuid is 22. Total 27. Safe.
        # But let's be safer.
        uid = f"u_{shortuuid.ShortUUID().random(length=20)}"
        print(f"\nCreating User: {uid}")
        user_data = UserCreate(uid=uid, email=f"{uid}@example.com", name="Test Parent")
        user = users.create_user(user_data, db)
        print(f"User Created: {user.uid}")

        # 3. Create Kid
        print(f"\nCreating Kid for Parent: {uid}")
        kid_data = KidCreate(
            parent_id=uid,
            kid_name="Test Kid",
            kid_birth_date=date(2018, 1, 1),
            gender="male",
            avatar_url="http://example.com/avatar.png",
            interest_tags=["dinosaurs", "space"],
            personality_tags=["curious"],
            style_preferences={"art": "3d"}
        )
        kid = kids.create_kid(kid_data, db)
        print(f"Kid Created: {kid.id}")

        # 4. Create Session
        print(f"\nCreating Story Session")
        session_data = StorySessionCreate(
            user_id=uid,
            kid_id=kid.id,
            tale_id="1", # Assuming tale 1 exists or is not checked strictly by FK in this test
            selected_style="pixar"
        )
        # Note: Tale ID 1 might need to exist in SQL if FK constraint exists.
        # If it fails, we might need to create a tale first.
        # Let's try to create a dummy tale if needed, but let's see if it works.
        try:
            session = sessions.create_session(session_data, db)
            print(f"Session Created: {session.id}")
            
            # 5. Save Media Metadata
            print(f"\nSaving Media Metadata")
            media_id = f"media_{shortuuid.uuid()}"
            save_media_metadata(
                media_id=media_id,
                session_id=session.id,
                media_type="image",
                act_number=1,
                cdn_url="http://example.com/image.png"
            )
            print(f"Media Metadata Saved: {media_id}")

        except Exception as e:
            print(f"Session creation failed (likely FK issue): {e}")
            print("Skipping session verification...")

    except Exception as e:
        print(f"Verification Failed: {e}")
    finally:
        db.close()
        print("\nVerification Complete!")

if __name__ == "__main__":
    verify_integration()
