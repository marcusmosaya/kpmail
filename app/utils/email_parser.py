import os
from typing import Optional, Dict


def parse_raw_email(raw_message: str) -> dict:
    lines = raw_message.split("\n")
    headers = {}
    body_start = 0
    in_headers = True
    in_body = False
    body_lines = []
    boundary = None
    content_type = "text/plain"
    charset = "utf-8"
    subject = ""
    from_addr = ""
    to_addr = ""

    for i, line in enumerate(lines):
        if in_headers and line.strip() == "":
            in_headers = False
            in_body = True
            body_start = i + 1
            continue
        if in_headers:
            if ": " in line:
                key, value = line.split(": ", 1)
                headers[key.lower()] = value.strip()
                if key.lower() == "subject":
                    subject = value.strip()
                elif key.lower() == "from":
                    from_addr = value.strip()
                elif key.lower() == "to":
                    to_addr = value.strip()
                elif key.lower() == "content-type" and "boundary=" in value:
                    bPart = value.split("boundary=")
                    if len(bPart) > 1:
                        boundary = bPart[1].strip('"')
            continue
        if in_body:
            body_lines.append(line)

    body = "\n".join(body_lines)

    parts = []
    if boundary and body:
        body_sections = body.split(f"--{boundary}")
        for section in body_sections:
            if not section.strip() or section.strip() in ("--", ""):
                continue
            section_text = section.strip()
            if section_text.startswith("--"):
                section_text = section_text[2:].strip()
            part_headers = {}
            part_body = section_text
            for line in section_text.split("\n"):
                if ": " in line and not line.startswith(" "):
                    key, value = line.split(": ", 1)
                    part_headers[key.lower()] = value.strip()
                elif line.strip() == "":
                    part_body = "\n".join(section_text.split("\n")[section_text.split("\n").index(line) + 1:])
                    break
            content_subtype = part_headers.get("content-type", "").split(";")[0].strip()
            parts.append({"content_type": content_subtype, "body": part_body, "headers": part_headers})

    return {
        "subject": subject,
        "from": from_addr,
        "to": to_addr,
        "headers": headers,
        "body": body,
        "content_type": content_type,
        "charset": charset,
        "boundary": boundary,
        "parts": parts,
    }