# app/tasks/email_tasks.py
from app.celery_app import celery_app
import logging

logger = logging.getLogger(__name__)


@celery_app.task(name="send_registration_confirmation")
def send_registration_confirmation(
    email: str,
    name: str,
    event_title: str,
    bib_number: int,
):
    """Письмо когда организатор подтвердил регистрацию"""
    logger.info(
        f"Письмо → {email}: "
        f"Ваша регистрация на '{event_title}' подтверждена. "
        f"Ваш номер участника: {bib_number}"
    )


@celery_app.task(name="send_event_reminder")
def send_event_reminder(
    email: str,
    name: str,
    event_title: str,
    event_date: str,
    location: str,
):
    """Напоминание за день до забега"""
    logger.info(
        f"Письмо → {email}: "
        f"Напоминание: завтра забег '{event_title}'. "
        f"Дата: {event_date}, место: {location}"
    )