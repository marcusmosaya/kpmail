import uuid
from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies import get_current_user, get_db_session
from app.services.email_service import list_emails, get_email, delete_email, move_email, search_emails, store_email
from app.schemas.email import EmailCreate, EmailResponse, EmailMove
from app.database.models.user import User
from app.services.email_service import list_mailboxes

router = APIRouter(prefix="/messages", tags=["messages"])


@router.post("/send", response_model=EmailResponse)
async def send_message(
    email_data: EmailCreate,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    from app.services.email_service import store_email
    from app.services.smtp_service import send_email
    try:
        result = await send_email(
            to=email_data.to,
            cc=email_data.cc,
            bcc=email_data.bcc,
            subject=email_data.subject,
            body=email_data.body,
        )
    except OSError as exc:
        raise HTTPException(status_code=502, detail="SMTP server is unavailable") from exc
    mailboxes = await list_mailboxes(db, current_user.id)
    sent_mailbox = next((mailbox for mailbox in mailboxes if mailbox.name.lower() == "sent"), None)
    if sent_mailbox is None:
        from app.services.email_service import create_mailbox
        sent_mailbox = await create_mailbox(db, current_user.id, "Sent")
    sent_email = await store_email(
        db=db,
        mailbox_id=sent_mailbox.id,
        message={
            "message_id": result.get("message_id", str(uuid.uuid4())),
            "subject": email_data.subject,
            "body": email_data.body,
            "raw_message": "",
            "size": len(email_data.subject or "") + len(email_data.body or ""),
            "sender_id": current_user.id,
            "sent_at": datetime.utcnow(),
        },
    )
    local_recipients = {address.lower() for address in [*email_data.to, *email_data.cc, *email_data.bcc]}
    if local_recipients:
        recipients = await db.execute(select(User).where(User.email.in_(local_recipients)))
        for recipient in recipients.scalars():
            recipient_mailboxes = await list_mailboxes(db, recipient.id)
            inbox = next((mailbox for mailbox in recipient_mailboxes if mailbox.name.lower() == "inbox"), None)
            if inbox is None:
                from app.services.email_service import create_mailbox
                inbox = await create_mailbox(db, recipient.id, "Inbox")
            await store_email(
                db=db,
                mailbox_id=inbox.id,
                message={
                    "message_id": f"{result.get('message_id', uuid.uuid4())}.{uuid.uuid4()}",
                    "subject": email_data.subject,
                    "body": email_data.body,
                    "raw_message": "",
                    "size": len(email_data.subject or "") + len(email_data.body or ""),
                    "sender_id": current_user.id,
                    "sent_at": datetime.utcnow(),
                },
            )
    return sent_email


@router.get("/inbox", response_model=list[EmailResponse])
async def read_inbox(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    mailboxes = await list_mailboxes(db, current_user.id)
    if not mailboxes:
        return []
    inbox = [mb for mb in mailboxes if mb.name.lower() == "inbox"]
    if not inbox:
        return []
    emails = await list_emails(db, inbox[0].id, current_user.id, limit=limit, offset=offset)
    return emails


@router.get("/sent", response_model=list[EmailResponse])
async def read_sent(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    mailboxes = await list_mailboxes(db, current_user.id)
    sent = next((mailbox for mailbox in mailboxes if mailbox.name.lower() == "sent"), None)
    if sent is None:
        return []
    return await list_emails(db, sent.id, current_user.id, limit=limit, offset=offset)


@router.get("/search", response_model=list[EmailResponse])
async def search_messages(
    q: str = Query(..., min_length=1),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    return await search_emails(db, current_user.id, q)


@router.get("/{email_id}", response_model=EmailResponse)
async def read_email(
    email_id: int,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    email = await get_email(db, email_id, current_user.id)
    return email


@router.delete("/{email_id}")
async def delete_message(
    email_id: int,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    await delete_email(db, email_id, current_user.id)
    return {"status": "deleted"}


@router.put("/{email_id}/move", response_model=EmailResponse)
async def move_message(
    email_id: int,
    move_data: EmailMove,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    email = await move_email(db, email_id, current_user.id, move_data.target_mailbox_id)
    return email
