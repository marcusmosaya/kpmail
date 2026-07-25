from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from typing import Optional
from app.core.security import decode_access_token
from app.core.exceptions import AuthenticationException
from app.database.session import async_session_maker
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.models.user import User

security = HTTPBearer(auto_error=False)


async def get_db_session(request: Request) -> AsyncSession:
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_db_session),
) -> User:
    if credentials is None:
        raise AuthenticationException("Not authenticated")
    payload = decode_access_token(credentials.credentials)
    if payload is None:
        raise AuthenticationException("Invalid or expired token")
    user_id = payload.get("sub")
    if user_id is None:
        raise AuthenticationException("Invalid token payload")
    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        raise AuthenticationException("Invalid token payload")
    from sqlalchemy import select
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        raise AuthenticationException("User not found")
    return user
