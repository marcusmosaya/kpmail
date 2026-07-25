import base64
from typing import Optional
from app.dependencies import get_db_session
from app.services.user_service import get_user_by_email
from app.core.security import verify_password


async def authenticate_smtp_user(username: str, password: str) -> Optional[dict]:
    try:
        async for db in get_db_session(None):
            user = await get_user_by_email(db, username)
            if user and verify_password(password, user.password_hash):
                return {"authenticated": True, "user_id": user.id}
    except Exception:
        pass
    return None
