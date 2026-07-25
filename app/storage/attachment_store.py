import os
from typing import Optional
from app.config import settings

STORAGE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data", "attachments")


async def save_attachment(filename: str, content: bytes, mime_type: Optional[str] = None) -> dict:
    os.makedirs(STORAGE_DIR, exist_ok=True)
    file_id = os.urandom(16).hex()
    ext = os.path.splitext(filename)[1] or ".bin"
    safe_name = f"{file_id}{ext}"
    file_path = os.path.join(STORAGE_DIR, safe_name)
    with open(file_path, "wb") as f:
        f.write(content)
    return {"path": file_path, "filename": filename, "mime_type": mime_type, "file_size": len(content)}


async def read_attachment(file_path: str) -> Optional[bytes]:
    if not os.path.exists(file_path):
        return None
    with open(file_path, "rb") as f:
        return f.read()


async def delete_attachment(file_path: str) -> bool:
    if os.path.exists(file_path):
        os.remove(file_path)
        return True
    return False