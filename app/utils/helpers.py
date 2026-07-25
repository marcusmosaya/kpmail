from datetime import datetime, timezone
import hashlib
import secrets


def generate_message_id() -> str:
    return hashlib.md5(secrets.token_bytes(16)).hexdigest() + "@kpmail.local"


def calculate_size(data: bytes) -> int:
    return len(data)


def format_bytes(size: int) -> str:
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024:
            return f"{size:.1f}{unit}"
        size /= 1024
    return f"{size:.1f}TB"


def safe_str(obj) -> str:
    return str(obj) if obj is not None else ""


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def truncate(s: str, max_len: int = 500) -> str:
    return s[:max_len] if len(s) > max_len else s