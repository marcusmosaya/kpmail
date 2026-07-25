import uuid
from datetime import datetime, timezone, timedelta
from typing import Optional
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.models.user import User
from app.database.models.token import Token
from app.core.security import create_access_token, create_refresh_token, decode_refresh_token, verify_password
from app.core.exceptions import AuthenticationException, NotFoundException
from app.schemas.auth import LoginRequest


async def authenticate_user(db: AsyncSession, email: str, password: str) -> User:
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if user is None or not verify_password(password, user.password_hash):
        raise AuthenticationException("Invalid email or password")
    if not user.is_active:
        raise AuthenticationException("Account is disabled")
    return user


async def register_user(db: AsyncSession, email: str, password: str, username: str, display_name: Optional[str] = None) -> User:
    result = await db.execute(select(User).where(User.email == email))
    if result.scalar_one_or_none():
        raise AuthenticationException("Email already registered")
    from app.core.security import hash_password
    user = User(
        username=username,
        email=email,
        password_hash=hash_password(password),
        display_name=display_name,
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)
    return user


async def create_tokens(db: AsyncSession, user_id: int) -> dict:
    access_token = create_access_token(str(user_id))
    refresh_token = create_refresh_token(str(user_id))
    expires_at = datetime.utcnow() + timedelta(days=7)
    token = Token(user_id=user_id, refresh_token=refresh_token, expires_at=expires_at)
    db.add(token)
    await db.flush()
    return {"access_token": access_token, "refresh_token": refresh_token}


async def refresh_access_token(db: AsyncSession, refresh_token_str: str) -> dict:
    payload = decode_refresh_token(refresh_token_str)
    if payload is None:
        raise AuthenticationException("Invalid refresh token")
    user_id = payload.get("sub")
    if user_id is None:
        raise AuthenticationException("Invalid refresh token")
    result = await db.execute(
        select(Token).where(Token.refresh_token == refresh_token_str, Token.user_id == int(user_id))
    )
    token = result.scalar_one_or_none()
    if token is None:
        raise AuthenticationException("Refresh token not found")
    if token.expires_at < datetime.utcnow():
        await db.delete(token)
        await db.flush()
        raise AuthenticationException("Refresh token expired")
    new_access = create_access_token(str(user_id))
    return {"access_token": new_access, "refresh_token": refresh_token_str}


async def authenticate_user_for_smtp(username: str, password: str) -> Optional[User]:
    try:
        from app.database.session import async_session_maker
        async with async_session_maker() as db:
            result = await db.execute(select(User).where(User.email == username))
            user = result.scalar_one_or_none()
            if user and verify_password(password, user.password_hash):
                return user
    except Exception:
        pass
    return None


async def cleanup_expired_tokens(db: AsyncSession) -> int:
    now = datetime.utcnow()
    result = await db.execute(delete(Token).where(Token.expires_at < now))
    await db.flush()
    return result.rowcount
