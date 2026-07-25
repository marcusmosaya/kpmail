from fastapi import APIRouter, Depends
from app.dependencies import get_current_user, get_db_session
from app.services.user_service import list_users, update_user, delete_user
from app.schemas.user import UserResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.models.user import User

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=list[UserResponse])
async def list_users_route(
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    return await list_users(db)


@router.put("/{user_id}", response_model=UserResponse)
async def update_user_route(
    user_id: int,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    return await update_user(db, user_id, display_name=current_user.display_name)


@router.delete("/{user_id}")
async def delete_user_route(
    user_id: int,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    await delete_user(db, user_id)
    return {"status": "deleted"}
