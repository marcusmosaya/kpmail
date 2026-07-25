from enum import Enum
from dataclasses import dataclass, field
from typing import Optional
import structlog

logger = structlog.get_logger()


class IMAPState(Enum):
    NONAUTH = "NONAUTH"
    AUTH = "AUTH"
    SELECTED = "SELECTED"
    LOGOUT = "LOGOUT"


@dataclass
class IMAPSession:
    reader: any = None
    writer: any = None
    state: IMAPState = IMAPState.NONAUTH
    authenticated: bool = False
    username: Optional[str] = None
    selected_mailbox: Optional[str] = None
    idle: bool = False
    capabilities: list = field(default_factory=lambda: [
        "IMAP4rev1",
        "SASL-IR",
        "UTF8=ACCEPT",
        "ID",
    ])
    tags_in_use: set = field(default_factory=set)
    pending_literal: Optional[tuple] = None

    def reset(self):
        self.state = IMAPState.NONAUTH
        self.authenticated = False
        self.username = None
        self.selected_mailbox = None
        self.idle = False
        self.pending_literal = None

    def is_authenticated(self) -> bool:
        return self.state in (IMAPState.AUTH, IMAPState.SELECTED)

    def is_selected(self) -> bool:
        return self.state == IMAPState.SELECTED

    def transition_to(self, new_state: IMAPState):
        logger.debug("imap_state_transition", old_state=self.state.value, new_state=new_state.value)
        self.state = new_state

    async def send(self, data: bytes):
        if self.writer:
            self.writer.write(data)
            await self.writer.drain()

    async def send_line(self, line: str):
        await self.send(line.encode("utf-8") + b"\r\n")

    async def close(self):
        self.transition_to(IMAPState.LOGOUT)
        if self.writer:
            try:
                self.writer.close()
                await self.writer.wait_closed()
            except Exception:
                pass
