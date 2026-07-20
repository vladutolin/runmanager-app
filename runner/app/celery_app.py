from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "runner-api",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=["app.tasks.notification_tasks", "app.tasks.email_tasks"],
)

celery_app.conf.update(
    task_serializer='json',
    result_serializer="json",
    accept_content=["json"],
    timezone="Europe/Moscow",
    enable_utc=True,
    task_max_retries=3,
    task_default_retry_delay=60,
)

