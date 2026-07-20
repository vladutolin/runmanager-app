from app.celery_app import celery_app
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

@celery_app.task(
    bind=True,
    max_retries=3,
    default_retry_delay=60,
    name="notify_results_published",
)
def notify_results_published(self, event_id: int, event_title: str, results: list[dict]):
    logger.info(f"Отправка уведомлений для забега {event_id}, участников: {len(results)}")
    failed = []
    for result in results:
        try:
            send_result_notification(
                email=result["email"],
                name=result["name"],
                event_title=event_title,
                finish_time=result["finish_time"],
                absolute_place=result["absolute_place"],
            )
        except Exception as e:
            logger.error(f"Ошибка отправки на {result['email']}: {e}")
            failed.append(result["email"])

    if failed:
        logger.warning(f"Не удалось отправить: {failed}")

    return {"sent": len(results) - len(failed), "failed": len(failed)}

def send_result_notification(
    email: str,
    name: str,
    event_title: str,
    finish_time: str,
    absolute_place: int,
):
    """
    Реальная отправка письма.
    Пока просто логируем — в проде здесь будет SMTP или сервис типа SendGrid.
    """
    logger.info(
        f"Письмо → {email}: "
        f"Результаты забега '{event_title}'. "
        f"{name}, ваше время: {finish_time}, место: {absolute_place}"
    )