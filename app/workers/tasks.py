from celery import Celery
from app.config import settings

celery_app = Celery(
    "kpmail",
    broker=settings.redis_url,
    backend=settings.redis_url,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_routes={
        "workers.tasks.deliver_email": {"queue": "outbound"},
        "workers.tasks.retry_delivery": {"queue": "retry"},
        "workers.tasks.spam_check": {"queue": "processing"},
        "workers.tasks.virus_scan": {"queue": "processing"},
        "workers.tasks.cleanup": {"queue": "maintenance"},
        "workers.tasks.index_emails": {"queue": "maintenance"},
        "workers.tasks.send_notification": {"queue": "notifications"},
    },
)