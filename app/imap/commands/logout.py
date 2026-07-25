from typing import Optional
from app.imap.commands.base import BaseCommand
from app.imap.session import IMAPSession
from app.imap.responses import Response


class LogoutCommand(BaseCommand):
    name = "LOGOUT"

    async def handle(self, session: IMAPSession, args: list, literal: Optional[dict] = None) -> str:
        tag = args[0] if args else "*"
        session.reset()
        return f"{tag} BYE Logging out\r\n"
