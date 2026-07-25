from sqlalchemy import String, Integer, DateTime, ForeignKey, BigInteger, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timezone
from app.database.base import Base


class Email(Base):
    __tablename__ = "emails"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    message_id: Mapped[str] = mapped_column(String(255), unique=True, nullable=True)
    subject: Mapped[str] = mapped_column(Text, nullable=True)
    body: Mapped[str] = mapped_column(Text, nullable=True)
    sender_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    mailbox_id: Mapped[int] = mapped_column(Integer, ForeignKey("mailboxes.id", ondelete="CASCADE"), nullable=False)
    received_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    sent_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    size: Mapped[int] = mapped_column(BigInteger, default=0)
    flags: Mapped[str] = mapped_column(String(255), default="")
    raw_message: Mapped[str] = mapped_column(Text, nullable=True)

    sender: Mapped["User"] = relationship("User", back_populates="emails_sent", foreign_keys=[sender_id])
    mailbox: Mapped["Mailbox"] = relationship("Mailbox", back_populates="emails")
    attachments: Mapped[list] = relationship("Attachment", back_populates="email", cascade="all, delete-orphan")
