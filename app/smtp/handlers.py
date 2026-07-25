import asyncio
from aiosmtpd.smtp import SMTP as AsyncSMTP
from aiosmtpd.handlers import Message
from email import message_from_bytes
from app.config import settings
from app.services.email_service import store_email_in_db
from app.storage.message_store import save_raw_message
from app.storage.attachment_store import save_attachment
import email as email_lib
import structlog

logger = structlog.get_logger()


class MessageHandler(Message):
    async def handle_RCPT(self, server, session, envelope, address, rcpt_options):
        envelope.rcpt_tos.append(address)
        return "250 OK"

    async def handle_DATA(self, server, session, envelope):
        raw_message = envelope.original_content.decode("utf-8", errors="replace")
        parsed = parse_incoming_message(raw_message, envelope)
        logger.info("message_received", from_addr=envelope.mail_from, to_addrs=envelope.rcpt_tos)
        try:
            await store_email_in_db(parsed, envelope)
        except Exception as e:
            logger.error("failed_to_store_message", error=str(e))
            return "554 Transaction failed"
        return "250 Message accepted for delivery"


def parse_incoming_message(raw_message: str, envelope) -> dict:
    msg = email_lib.message_from_string(raw_message)
    subject = msg.get("Subject", "")
    from_addr = msg.get("From", envelope.mail_from or "")
    to_addrs = envelope.rcpt_tos
    cc = msg.get("Cc", "")
    body = ""
    attachments = []

    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            if content_type == "text/plain" and not body:
                body = part.get_payload(decode=True).decode("utf-8", errors="replace")
            elif content_type.startswith("application/") or content_type.startswith("image/"):
                filename = part.get_filename()
                if filename:
                    attachments.append({
                        "filename": filename,
                        "mime_type": content_type,
                        "data": part.get_payload(decode=True),
                    })
    else:
        charset = msg.get_content_charset() or "utf-8"
        body = msg.get_payload(decode=True).decode(charset, errors="replace")

    message_id = msg.get("Message-ID", "")

    return {
        "message_id": message_id,
        "subject": subject,
        "body": body,
        "from_addr": from_addr,
        "to_addrs": to_addrs,
        "cc": cc,
        "raw_message": raw_message,
        "attachments": attachments,
    }