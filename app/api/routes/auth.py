from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies import get_db_session
from app.schemas.auth import LoginRequest, RegisterRequest, LoginResponse, RefreshRequest
from app.services.auth_service import authenticate_user, create_tokens, refresh_access_token
from app.services.user_service import create_user
from app.services.redis_cache import rate_limit
from app.core.exceptions import AuthenticationException, ValidationException

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
async def login(
    data: LoginRequest,
    db: AsyncSession = Depends(get_db_session),
):
    is_allowed = await rate_limit(f"login:{data.email}", max_requests=10, window_seconds=60)
    if not is_allowed:
        raise ValidationException("Too many login attempts")
    user = await authenticate_user(db, data.email, data.password)
    tokens = await create_tokens(db, user.id)
    return LoginResponse(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        user={
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "display_name": user.display_name,
            "is_active": user.is_active,
        },
    )


@router.post("/register", response_model=LoginResponse)
async def register(
    data: RegisterRequest,
    db: AsyncSession = Depends(get_db_session),
):
    user = await create_user(db, data)
    tokens = await create_tokens(db, user.id)
    return LoginResponse(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        user={
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "display_name": user.display_name,
            "is_active": user.is_active,
        },
    )


@router.post("/refresh", response_model=LoginResponse)
async def refresh(
    data: RefreshRequest,
    db: AsyncSession = Depends(get_db_session),
):
    tokens = await refresh_access_token(db, data.refresh_token)
    return LoginResponse(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        user={},
    )
