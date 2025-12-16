import random
import string

def generate_id(prefix: str = "", length: int = 12) -> str:
    """랜덤 ID 생성 (동화/세션/비디오용)"""
    characters = string.ascii_letters + string.digits
    rand = ''.join(random.choices(characters, k=length))
    return f"{prefix}{rand}"
