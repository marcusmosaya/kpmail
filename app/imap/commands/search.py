from typing import Optional
from app.imap.commands.base import BaseCommand
from app.imap.session import IMAPSession
from app.imap.responses import Response


class SearchCommand(BaseCommand):
    name = "SEARCH"

    async def handle(self, session: IMAPSession, args: list, literal: Optional[dict] = None) -> str:
        tag = args[0] if args else "*"
        return Response.ok(tag, "SEARCH completed")
