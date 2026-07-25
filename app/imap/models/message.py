from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Message:
    id: int
    mailbox_id: int
    uid: int
    flags: list[str]
    internal_date: datetime
    size: int
    raw_data: bytes
    envelope: Optional[dict] = None
    body_structure: Optional[dict] = None
