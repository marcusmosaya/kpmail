from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession


class MaildirStorage:
    def __init__(self, base_path: str):
        self.base_path = base_path

    async def list_mailboxes(self, user_id: int) -> list[dict]:
        return []

    async def get_messages(self, mailbox_id: int) -> list[dict]:
        return []

    async def append_message(self, mailbox_id: int, raw_message: bytes, flags: list[str]) -> int:
        return 0

    async def get_message(self, message_id: int) -> Optional[bytes]:
        return None
