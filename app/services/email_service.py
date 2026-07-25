import uuid
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.models.email import Email
from app.database.models.mailbox import Mailbox
from app.database.models.user import User
from app.core.exceptions import NotFoundException, AuthorizationException


async def list_mailboxes(db: AsyncSession, user_id: int) -> list[Mailbox]:
    result = await db.execute(select(Mailbox).where(Mailbox.user_id == user_id))
    return list(result.scalars().all())


async def get_mailbox(db: AsyncSession, mailbox_id: int, user_id: int) -> Mailbox:
    result = await db.execute(select(Mailbox).where(Mailbox.id == mailbox_id, Mailbox.user_id == user_id))
    mailbox = result.scalar_one_or_none()
    if mailbox is None:
        raise NotFoundException("Mailbox not found")
    return mailbox


async def create_mailbox(db: AsyncSession, user_id: int, name: str) -> Mailbox:
    mailbox = Mailbox(user_id=user_id, name=name)
    db.add(mailbox)
    await db.flush()
    await db.refresh(mailbox)
    return mailbox


async def delete_mailbox(db: AsyncSession, mailbox_id: int, user_id: int) -> None:
    mailbox = await get_mailbox(db, mailbox_id, user_id)
    await db.delete(mailbox)
    await db.flush()


async def list_emails(db: AsyncSession, mailbox_id: int, user_id: int, limit: int = 50, offset: int = 0) -> list[Email]:
    await get_mailbox(db, mailbox_id, user_id)
    result = await db.execute(
        select(Email)
        .where(Email.mailbox_id == mailbox_id)
        .order_by(Email.received_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return list(result.scalars().all())


async def get_email(db: AsyncSession, email_id: int, user_id: int) -> Email:
    result = await db.execute(
        select(Email)
        .join(Mailbox)
        .where(Email.id == email_id, Mailbox.user_id == user_id)
    )
    email = result.scalar_one_or_none()
    if email is None:
        raise NotFoundException("Email not found")
    return email


async def delete_email(db: AsyncSession, email_id: int, user_id: int) -> None:
    email = await get_email(db, email_id, user_id)
    await db.delete(email)
    await db.flush()


async def move_email(db: AsyncSession, email_id: int, user_id: int, target_mailbox_id: int) -> Email:
    email = await get_email(db, email_id, user_id)
    target = await get_mailbox(db, target_mailbox_id, user_id)
    email.mailbox_id = target_mailbox_id
    await db.flush()
    await db.refresh(email)
    return email


async def search_emails(db: AsyncSession, user_id: int, query: str, limit: int = 50) -> list[Email]:
    result = await db.execute(
        select(Email)
        .join(Mailbox)
        .where(Mailbox.user_id == user_id)
        .where(
            Email.subject.ilike(f"%{query}%")
            | Email.body.ilike(f"%{query}%")
        )
        .limit(limit)
    )
    return list(result.scalars().all())


async def store_email(db: AsyncSession, mailbox_id: int, message: dict) -> Email:
    email = Email(
        message_id=message.get("message_id", str(uuid.uuid4())),
        subject=message.get("subject"),
        body=message.get("body"),
        sender_id=message.get("sender_id"),
        mailbox_id=mailbox_id,
        raw_message=message.get("raw_message"),
        size=message.get("size", 0),
        sent_at=message.get("sent_at"),
        flags=message.get("flags", ""),
    )
    db.add(email)
    await db.flush()
    await db.refresh(email)
    return email


async def store_email_in_db(message: dict, envelope) -> list[Email]:
    """Store an incoming SMTP message in each local recipient's Inbox."""
    from app.database.base import async_session_maker

    recipients = {address.lower() for address in envelope.rcpt_tos}
    stored = []
    async with async_session_maker() as db:
        result = await db.execute(select(User).where(User.email.in_(recipients)))
        for user in result.scalars():
            inbox_result = await db.execute(
                select(Mailbox).where(Mailbox.user_id == user.id, Mailbox.name.ilike("inbox"))
            )
            inbox = inbox_result.scalar_one_or_none()
            if inbox is None:
                inbox = Mailbox(user_id=user.id, name="Inbox")
                db.add(inbox)
                await db.flush()
            stored.append(await store_email(db, inbox.id, message))
        await db.commit()
    return stored
