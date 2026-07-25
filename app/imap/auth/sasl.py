from typing import Optional
from app.imap.session import IMAPSession


class SASLAuth:
    async def authenticate(self, session: IMAPSession, mechanism: str, initial_response: str) -> bool:
        return False

    async def list_mechanisms(self) -> list[str]:
        return []
