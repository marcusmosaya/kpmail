from abc import ABC, abstractmethod
from typing import Optional
from app.imap.session import IMAPSession
from app.imap.responses import Response
from app.imap.state import StateMachine, IMAPState
import structlog

logger = structlog.get_logger()


class BaseCommand(ABC):
    name: str = ""
    requires_auth: bool = False
    requires_selection: bool = False

    def __init__(self):
        if not self.name:
            raise ValueError("Command name must be set")

    async def execute(self, session: IMAPSession, args: list, literal: Optional[dict] = None) -> str:
        state_machine = StateMachine(session)
        if not state_machine.can_execute(self.name):
            return Response.bad(args[0] if args else "*", f"{self.name} not allowed in current state")

        result = await self.handle(session, args, literal)
        if result.startswith("* ") or result.startswith("+ "):
            return result
        tag = args[0] if args else "*"
        if result.startswith(f"{tag} "):
            return result
        return Response.ok(tag, result)

    @abstractmethod
    async def handle(self, session: IMAPSession, args: list, literal: Optional[dict] = None) -> str:
        pass

    def _validate_tag(self, args: list) -> Optional[str]:
        if not args:
            return "*"
        return args[0]
