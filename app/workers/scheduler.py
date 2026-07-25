from app.workers.tasks import celery_app
from tenacity import retry, stop_after_attempt, wait_exponential
import structlog

logger = structlog.get_logger()


@celery_app.task(name="workers.tasks.deliver_email", bind=True, max_retries=3)
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=30))
def deliver_email(self, email_id: int):
    logger.info("delivering_email", email_id=email_id)
    return {"status": "delivered", "email_id": email_id}


@celery_app.task(name="workers.tasks.retry_delivery", bind=True, max_retries=5)
@retry(stop=stop_after_attempt(5), wait=wait_exponential(multiplier=1, min=5, max=60))
def retry_delivery(self, message_id: str):
    logger.info("retrying_delivery", message_id=message_id)
    return {"status": "retried", "message_id": message_id}


@celery_app.task(name="workers.tasks.spam_check")
def spam_check(email_id: int):
    logger.info("running_spam_check", email_id=email_id)
    return {"status": "clean", "email_id": email_id}


@celery_app.task(name="workers.tasks.virus_scan")
def virus_scan(email_id: int):
    logger.info("running_virus_scan", email_id=email_id)
    return {"status": "clean", "email_id": email_id}


@celery_app.task(name="workers.tasks.cleanup")
def cleanup():
    logger.info("running_cleanup")
    return {"status": "completed"}


@celery_app.task(name="workers.tasks.index_emails")
def index_emails():
    logger.info("indexing_emails")
    return {"status": "indexed"}


@celery_app.task(name="workers.tasks.send_notification")
def send_notification(user_id: int, event: str):
    logger.info("sending_notification", user_id=user_id, event=event)
    return {"status": "notified"}
