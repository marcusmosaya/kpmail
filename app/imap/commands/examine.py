from typing import Optional
from app.imap.commands.base import BaseCommand
from app.imap.session import IMAPSession
from app.imap.responses import Response


class ExamineCommand(BaseCommand):
    name = "EXAMINE"

    async def handle(self, session: IMAPSession, args: list, literal: Optional[dict] = None) -> str:
        if len(args) < 2:
            return Response.bad(args[0] if args else "*", "EXAMINE requires mailbox name")
        tag = args[0]
        mailbox = args[1]
        session.selected_mailbox = mailbox
        session.transition_to(session.state.__class__.SELECTED)
        return Response.ok(tag, "[READ-ONLY] EXAMINE completed")
