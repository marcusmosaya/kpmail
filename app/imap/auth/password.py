from typing import Optional
from app.imap.session import IMAPSession


class PasswordAuth:
    async def authenticate(self, session: IMAPSession, username: str, password: str) -> bool:
        return False

    async def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return False
