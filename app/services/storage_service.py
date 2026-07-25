import asyncpg
from app.config import settings
import structlog

logger = structlog.get_logger()

pool = None


async def get_pool():
    global pool
    if pool is None:
        pool = await asyncpg.create_pool(
            dsn=settings.database_url,
            min_size=5,
            max_size=20,
        )
    return pool


async def store_message(raw_message: str, sender: str, recipients: list[str], subject: str) -> dict:
    p = await get_pool()
    async with p.acquire() as conn:
        message_id = await conn.fetchval(
            "INSERT INTO emails (message_id, subject, body, raw_message, size) VALUES ($1, $2, $3, $4, $5) RETURNING id",
            raw_message.split("Message-ID:")[1].split("\n")[0].strip() if "Message-ID:" in raw_message else "",
            subject,
            raw_message,
            raw_message,
            len(raw_message),
        )
    return {"message_id": message_id}


async def get_message(message_id: int) -> Optional[dict]:
    p = await get_pool()
    async with p.acquire() as conn:
        row = await conn.fetchrow("SELECT * FROM emails WHERE id = $1", message_id)
        if row:
            return dict(row)
    return None