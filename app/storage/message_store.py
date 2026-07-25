import os
from typing import Optional
from app.config import settings

ATTACHMENT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data", "messages")


async def save_raw_message(message_id: str, raw_message: str) -> str:
    os.makedirs(ATTACHMENT_DIR, exist_ok=True)
    file_path = os.path.join(ATTACHMENT_DIR, f"{message_id}.eml")
    with open(file_path, "w") as f:
        f.write(raw_message)
    return file_path


async def read_raw_message(message_id: str) -> Optional[str]:
    file_path = os.path.join(ATTACHMENT_DIR, f"{message_id}.eml")
    if not os.path.exists(file_path):
        return None
    with open(file_path, "r") as f:
        return f.read()


async def delete_raw_message(message_id: str) -> bool:
    file_path = os.path.join(ATTACHMENT_DIR, f"{message_id}.eml")
    if os.path.exists(file_path):
        os.remove(file_path)
        return True
    return False