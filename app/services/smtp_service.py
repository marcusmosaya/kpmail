from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import smtplib
import uuid
import asyncio
from app.config import settings


def send_email_sync(to: list[str], subject: str, body: str, cc: list = None, bcc: list = None, attachments: list = None):
    msg = MIMEMultipart()
    msg["From"] = settings.default_user_email
    msg["To"] = ", ".join(to)
    msg["Subject"] = subject
    msg["Message-ID"] = f"<{uuid.uuid4()}@kpmail.local>"
    if cc:
        msg["Cc"] = ", ".join(cc)
    if bcc:
        msg["Bcc"] = ", ".join(bcc)
    msg.attach(MIMEText(body, "plain", "utf-8"))
    if attachments:
        for att in attachments:
            from email.mime.base import MIMEBase
            from email import encoders
            part = MIMEBase("application", "octet-stream")
            part.set_payload(att.get("data", b""))
            encoders.encode_base64(part)
            part.add_header("Content-Disposition", f'attachment; filename="{att.get("filename", "")}"')
            msg.attach(part)
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
        recipients = [*to, *(cc or []), *(bcc or [])]
        server.sendmail(settings.default_user_email, recipients, msg.as_string())
    return {"status": "sent", "message_id": msg["Message-ID"]}


async def send_email(to: list[str], subject: str, body: str, cc: list[str] | None = None,
                     bcc: list[str] | None = None, attachments: list | None = None) -> dict:
    return await asyncio.to_thread(send_email_sync, to, subject, body, cc, bcc, attachments)
