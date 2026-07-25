from typing import Optional
from app.imap.commands.base import BaseCommand
from app.imap.session import IMAPSession
from app.imap.responses import Response


class CapabilityCommand(BaseCommand):
    name = "CAPABILITY"

    async def handle(self, session: IMAPSession, args: list, literal: Optional[dict] = None) -> str:
        tag = args[0] if args else "*"
        caps = " ".join(session.capabilities)
        return f"* CAPABILITY {caps}\r\n{Response.ok(tag, 'CAPABILITY completed')}"
