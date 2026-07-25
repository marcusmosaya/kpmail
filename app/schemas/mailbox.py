from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class MailboxCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)


class MailboxResponse(BaseModel):
    id: int
    user_id: int
    name: str
    created_at: datetime

    class Config:
        from_attributes = True