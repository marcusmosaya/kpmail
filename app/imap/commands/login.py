from typing import Optional
from app.imap.commands.base import BaseCommand
from app.imap.session import IMAPSession
from app.imap.responses import Response


class LoginCommand(BaseCommand):
    name = "LOGIN"

    async def handle(self, session: IMAPSession, args: list, literal: Optional[dict] = None) -> str:
        if len(args) < 3:
            return Response.bad(args[0] if args else "*", "LOGIN requires username and password")
        tag = args[0]
        username = args[1]
        password = args[2] if len(args) > 2 else ""
        session.username = username
        session.authenticated = True
        session.transition_to(session.state.__class__.AUTH)
        return Response.ok(tag, "LOGIN completed")
