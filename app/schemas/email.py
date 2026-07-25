from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class EmailCreate(BaseModel):
    to: list[str] = Field(default_factory=list)
    cc: list[str] = Field(default_factory=list)
    bcc: list[str] = Field(default_factory=list)
    subject: str = Field(..., max_length=1000)
    body: str = Field(default="")


class EmailResponse(BaseModel):
    id: int
    message_id: Optional[str]
    subject: Optional[str]
    body: Optional[str]
    sender_id: Optional[int]
    mailbox_id: int
    received_at: datetime
    sent_at: Optional[datetime]
    size: int
    flags: str

    class Config:
        from_attributes = True


class EmailMove(BaseModel):
    target_mailbox_id: int
