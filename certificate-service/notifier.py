import logging

logger = logging.getLogger(__name__)


async def send_certificate_email(
    email: str,
    name: str,
    event_title: str,
    certificate_url: str,
) -> None:
    """
    Отправляет письмо со ссылкой на сертификат.
    Пока просто логируем — в проде здесь SMTP или SendGrid.
    """
    logger.info(
        f"Письмо → {email}: "
        f"Привет {name}! "
        f"Ваш сертификат финишёра забега '{event_title}' готов: "
        f"{certificate_url}"
    )