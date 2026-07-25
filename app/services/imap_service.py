import uuid
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.models.email import Email
from app.database.models.mailbox import Mailbox
from app.database.models.user import User
from app.core.exceptions import NotFoundException, AuthorizationException
import structlog

logger = structlog.get_logger()


async def list_folders(db: AsyncSession, user_id: int) -> list[dict]:
    result = await db.execute(select(Mailbox).where(Mailbox.user_id == user_id))
    mailboxes = list(result.scalars().all())
    return [{"id": mb.id, "name": mb.name, "delim": "/", "flags": ["\\HasNoChildren"]} for mb in mailboxes]


async def select_mailbox(db: AsyncSession, user_id: int, mailbox_name: str) -> Optional[Mailbox]:
    result = await db.execute(select(Mailbox).where(Mailbox.user_id == user_id, Mailbox.name == mailbox_name))
    return result.scalar_one_or_none()


async def search_messages(db: AsyncSession, user_id: int, criteria: dict) -> list[Email]:
    query = select(Email).join(Mailbox).where(Mailbox.user_id == user_id)
    if "SUBJECT" in criteria:
        query = query.where(Email.subject.ilike(f"%{criteria['SUBJECT']}%"))
    if "BODY" in criteria:
        query = query.where(Email.body.ilike(f"%{criteria['BODY']}%"))
    if "FROM" in criteria:
        query = query.where(Email.sender_id == criteria["FROM"])
    result = await db.execute(query)
    return list(result.scalars().all())


async def fetch_message(db: AsyncSession, user_id: int, email_id: int) -> Optional[Email]:
    result = await db.execute(
        select(Email).join(Mailbox).where(Email.id == email_id, Mailbox.user_id == user_id)
    )
    return result.scalar_one_or_none()


async def store_flags(db: AsyncSession, user_id: int, email_id: int, flags: list[str], silent: bool = False) -> Email:
    email = await fetch_message(db, user_id, email_id)
    if email is None:
        raise NotFoundException("Message not found")
    current_flags = set(email.flags.split()) if email.flags else set()
    new_flags = set(flags)
    if not silent:
        current_flags.update(new_flags)
    else:
        current_flags = new_flags
    email.flags = " ".join(sorted(current_flags))
    await db.flush()
    await db.refresh(email)
    return email


async def copy_message(db: AsyncSession, user_id: int, email_id: int, target_mailbox_id: int) -> Email:
    email = await fetch_message(db, user_id, email_id)
    if email is None:
        raise NotFoundException("Message not found")
    target = await db.execute(select(Mailbox).where(Mailbox.id == target_mailbox_id, Mailbox.user_id == user_id))
    target_mb = target.scalar_one_or_none()
    if target_mb is None:
        raise NotFoundException("Target mailbox not found")
    import copy
    new_email = Email(
        message_id=str(uuid.uuid4()),
        subject=email.subject,
        body=email.body,
        sender_id=email.sender_id,
        mailbox_id=target_mailbox_id,
        raw_message=email.raw_message,
        size=email.size,
        flags=email.flags,
    )
    db.add(new_email)
    await db.flush()
    await db.refresh(new_email)
    return new_email


async def expunge_mailbox(db: AsyncSession, user_id: int, mailbox_id: int) -> int:
    result = await db.execute(
        select(Email).join(Mailbox).where(Email.mailbox_id == mailbox_id, Mailbox.user_id == user_id)
    )
    emails = list(result.scalars().all())
    count = len(emails)
    for email in emails:
        await db.delete(email)
    await db.flush()
    return count