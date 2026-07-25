from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class User:
    id: int
    email: str
    password_hash: str
    is_active: bool = True
    created_at: datetime = None
