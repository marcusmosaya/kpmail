from fastapi import APIRouter, Depends
from app.dependencies import get_current_user, get_db_session
from app.services.email_service import list_mailboxes, create_mailbox, delete_mailbox
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.models.user import User
from app.schemas.mailbox import MailboxCreate, MailboxResponse

router = APIRouter(prefix="/mailboxes", tags=["mailboxes"])


@router.get("", response_model=list[MailboxResponse])
async def list_mailboxes_route(
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    mailboxes = await list_mailboxes(db, current_user.id)
    return mailboxes


@router.post("", response_model=MailboxResponse)
async def create_mailbox_route(
    data: MailboxCreate,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    mailbox = await create_mailbox(db, current_user.id, data.name)
    return mailbox


@router.delete("/{mailbox_id}")
async def delete_mailbox_route(
    mailbox_id: int,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    await delete_mailbox(db, mailbox_id, current_user.id)
    return {"status": "deleted"}
