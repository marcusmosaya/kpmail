import os
import re
from typing import Optional


def validate_email(email_str: str) -> bool:
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email_str) is not None


def validate_password(password: str) -> bool:
    return len(password) >= 8


def validate_username(username: str) -> bool:
    return bool(username) and 3 <= len(username) <= 100 and username.isalnum() or "_" in username


def sanitize_filename(filename: str) -> str:
    return os.path.basename(filename).replace("..", "").replace("/", "_").replace("\\", "_")


def parse_address(address_str: str) -> Optional[str]:
    match = re.match(r'^<?([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})>?$', address_str)
    if match:
        return match.group(1)
    return None


def parse_address_list(address_list_str: str) -> list[str]:
    addresses = []
    for addr in address_list_str.split(","):
        addr = addr.strip().strip("<>")
        if addr and validate_email(addr):
            addresses.append(addr)
    return addresses