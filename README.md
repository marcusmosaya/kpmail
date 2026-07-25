# KPMail

A full-featured email server built with FastAPI, PostgreSQL, Redis, and optional SMTP/IMAP servers.

## Features

- **REST API** - Send, receive, search, and manage emails
- **SMTP Server** - Receive incoming mail, authenticate users, queue outbound delivery
- **IMAP Server** - Full IMAP support (LOGIN, SELECT, LIST, SEARCH, FETCH, STORE, COPY, MOVE, EXPUNGE, IDLE)
- **User Management** - Registration, authentication, JWT tokens
- **Mailbox Management** - Create, delete, and organize mailboxes
- **Background Workers** - Outbound delivery, retry queue, spam checks, virus scanning, cleanup, indexing, notifications
- **Docker Compose** - Full-stack deployment with PostgreSQL, Redis, and mail server

## Tech Stack

| Component | Technology |
|-----------|-----------|
| REST API | FastAPI |
| ORM | SQLAlchemy 2.0 |
| Database | PostgreSQL |
| Cache | Redis |
| SMTP Server | aiosmtpd |
| SMTP Client | aiosmtplib |
| IMAP Server | Custom asyncio implementation |
| Authentication | JWT + Passlib (bcrypt) |
| Background Jobs | Celery + Redis |
| Migrations | Alembic |
| Validation | Pydantic v2 |
| ASGI Server | Uvicorn |

## Project Structure

```
email_server/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── dependencies.py
│   ├── api/
│   │   ├── routes/
│   │   │   ├── auth.py
│   │   │   ├── users.py
│   │   │   ├── messages.py
│   │   │   └── mailboxes.py
│   │   └── router.py
│   ├── core/
│   │   ├── security.py
│   │   ├── logging.py
│   │   ├── exceptions.py
│   │   └── middleware.py
│   ├── database/
│   │   ├── session.py
│   │   ├── base.py
│   │   ├── models/
│   │   │   ├── user.py
│   │   │   ├── email.py
│   │   │   ├── mailbox.py
│   │   │   ├── attachment.py
│   │   │   └── token.py
│   │   └── migrations/
│   ├── schemas/
│   │   ├── user.py
│   │   ├── email.py
│   │   ├── mailbox.py
│   │   └── auth.py
│   ├── services/
│   │   ├── smtp_service.py
│   │   ├── imap_service.py
│   │   ├── email_service.py
│   │   ├── user_service.py
│   │   ├── auth_service.py
│   │   └── redis_cache.py
│   ├── smtp/
│   │   ├── server.py
│   │   ├── handlers.py
│   │   └── authentication.py
│   ├── imap/
│   │   ├── server.py
│   │   ├── handlers.py
│   │   ├── folders.py
│   │   └── parser.py
│   ├── storage/
│   │   ├── message_store.py
│   │   ├── attachment_store.py
│   │   └── mailbox_store.py
│   ├── utils/
│   │   ├── email_parser.py
│   │   ├── mime.py
│   │   ├── validators.py
│   │   └── helpers.py
│   └── workers/
│       ├── tasks.py
│       └── scheduler.py
├── tests/
├── alembic/
├── docker/
│   ├── postgres/
│   ├── redis/
│   └── mail/
├── frontend/
├── docker-compose.yml
├── alembic.ini
├── requirements.txt
├── .env
└── README.md
```

## Quick Start

1. Copy `.env.example` to `.env` and configure the variables.
2. Run `docker-compose up -d` to start all services.
3. The API is available at `http://localhost:8000`.
4. API docs at `http://localhost:8000/docs`.

## API Endpoints

### Authentication
- `POST /auth/login` - Login with email and password
- `POST /auth/register` - Register a new user
- `POST /auth/refresh` - Refresh access token

### Messages
- `POST /messages/send` - Send an email
- `GET /messages/inbox` - Read inbox
- `GET /messages/{id}` - Read one email
- `DELETE /messages/{id}` - Delete an email
- `PUT /messages/{id}/move` - Move an email
- `GET /messages/search?q=...` - Search messages

### Mailboxes
- `GET /mailboxes` - List mailboxes
- `POST /mailboxes` - Create a mailbox
- `DELETE /mailboxes/{id}` - Delete a mailbox

## License

MIT