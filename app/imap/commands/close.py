from typing import Optional
from app.imap.commands.base import BaseCommand
from app.imap.session import IMAPSession
from app.imap.responses import Response


class CloseCommand(BaseCommand):
    name = "CLOSE"

    async def handle(self, session: IMAPSession, args: list, literal: Optional[dict] = None) -> str:
        tag = args[0] if args else "*"
        session.selected_mailbox = None
        session.transition_to(session.state.__class__.AUTH)
        return Response.ok(tag, "CLOSE completed")
