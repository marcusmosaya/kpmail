from typing import Optional
from app.imap.commands.base import BaseCommand
from app.imap.session import IMAPSession
from app.imap.responses import Response


class IdleCommand(BaseCommand):
    name = "IDLE"

    async def handle(self, session: IMAPSession, args: list, literal: Optional[dict] = None) -> str:
        tag = args[0] if args else "*"
        session.idle = True
        return Response.ok(tag, "IDLE completed")
