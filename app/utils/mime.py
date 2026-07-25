import email as email_lib
from typing import Optional


def build_mime_message(to: list[str], subject: str, body: str, cc: Optional[list[str]] = None, bcc: Optional[list[str]] = None, attachments: Optional[list[dict]] = None) -> str:
    from email.mime.multipart import MIMEMultipart
    from email.mime.text import MIMEText
    from email.mime.base import MIMEBase
    from email import encoders
    msg = MIMEMultipart()
    msg["To"] = ", ".join(to)
    msg["Subject"] = subject
    if cc:
        msg["Cc"] = ", ".join(cc)
    msg.attach(MIMEText(body, "plain", "utf-8"))
    if attachments:
        for att in attachments:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(att.get("data", b""))
            encoders.encode_base64(part)
            part.add_header("Content-Disposition", f'attachment; filename="{att.get("filename", "")}"')
            msg.attach(part)
    return msg.as_string()