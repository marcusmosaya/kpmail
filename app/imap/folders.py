async def list_folders(user_id: int, db) -> list[dict]:
    from app.services.email_service import list_mailboxes
    mailboxes = await list_mailboxes(db, user_id)
    return [{"id": mb.id, "name": mb.name, "delim": "/", "flags": ["\\HasNoChildren"]} for mb in mailboxes]


async def get_folder_info(folder_name: str, user_id: int, db) -> dict:
    from app.services.email_service import list_mailboxes
    mailboxes = await list_mailboxes(db, user_id)
    for mb in mailboxes:
        if mb.name.lower() == folder_name.lower():
            return {"id": mb.id, "name": mb.name, "delim": "/", "flags": ["\\HasNoChildren"]}
    return {"id": 0, "name": folder_name, "delim": "/", "flags": []}