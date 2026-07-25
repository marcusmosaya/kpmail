from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Mailbox:
    id: int
    user_id: int
    name: str
    delimiter: str = "/"
    flags: list[str] = None
    uid_validity: int = 0
    uid_next: int = 1
    created_at: datetime = None

    def __post_init__(self):
        if self.flags is None:
            self.flags = []
