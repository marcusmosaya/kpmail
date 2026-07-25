import structlog
from enum import Enum
from typing import Optional

logger = structlog.get_logger()


class IMAPState(Enum):
    NONAUTH = "NONAUTH"
    AUTH = "AUTH"
    SELECTED = "SELECTED"
    LOGOUT = "LOGOUT"


class StateMachine:
    def __init__(self, session):
        self.session = session

    def can_execute(self, command_name: str) -> bool:
        state = self.session.state
        if command_name in ("LOGOUT", "CAPABILITY", "NOOP", "ID"):
            return True
        if state == IMAPState.NONAUTH:
            return command_name in ("LOGIN", "AUTHENTICATE", "CAPABILITY", "NOOP", "ID")
        if state == IMAPState.AUTH:
            return command_name not in ("FETCH", "STORE", "SEARCH", "COPY", "EXPUNGE", "CLOSE", "CHECK")
        if state == IMAPState.SELECTED:
            return command_name not in ("SELECT", "EXAMINE")
        if state == IMAPState.LOGOUT:
            return False
        return False

    def transition(self, command_name: str, success: bool = True):
        if not success:
            return
        state = self.session.state
        if command_name == "LOGIN" and state == IMAPState.NONAUTH:
            self.session.transition_to(IMAPState.AUTH)
        elif command_name in ("SELECT", "EXAMINE") and state == IMAPState.AUTH:
            self.session.transition_to(IMAPState.SELECTED)
        elif command_name == "LOGOUT":
            self.session.transition_to(IMAPState.LOGOUT)
        elif command_name == "CLOSE" and state == IMAPState.SELECTED:
            self.session.transition_to(IMAPState.AUTH)
