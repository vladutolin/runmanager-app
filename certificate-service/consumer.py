import asyncio
import aio_pika
import json
import logging
from generator import generate_certificate
from storage import save_certificate
from notifier import send_certificate_email
import os
from dotenv import load_dotenv

load_dotenv()

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")

logger = logging.getLogger(__name__)


async def process_message(message: aio_pika.IncomingMessage) -> None:
    async with message.process():
        try:
            payload = json.loads(message.body)
            logger.info(f"Получено событие для {payload['event_title']}")

            for participant in payload["participants"]:
                pdf_path = await generate_certificate(
                    participant_name=participant["name"],
                    event_title=payload["event_title"],
                    event_date=payload["event_date"],
                    location=payload["location"],
                    distance_km=payload["distance"],
                    finish_time=participant["finish_time"],
                    absolute_place=participant["absolute_place"],
                    bib_number=participant["bib_number"],
                )

            certificate_url = await save_certificate(
                pdf_path=pdf_path,
                event_id=payload["event_id"],
                bib_number=participant["bib_number"],
            )

            await send_certificate_email(
                email=participant["email"],
                name=participant["name"],
                event_title=payload["event_title"],
                certificate_url=certificate_url,
            )
        except Exception as e:
            logger.error(f"Ошибка: {e}")
            raise


async def start_consuming() -> None:
    connection = await aio_pika.connect_robust(RABBITMQ_URL)

    async with connection:
        channel = await connection.channel()
        await channel.set_qos(prefetch_count=1)
        exchange = await channel.declare_exchange(
            "runmanager_events",
            aio_pika.ExchangeType.FANOUT,
            durable=True,
        )
        queue = await channel.declare_queue(
            "certificates",
            durable=True,
        )

        await queue.bind(exchange)
        logger.info("Certificate Service запущен...")
        await queue.consume(process_message)

        await asyncio.Future()
