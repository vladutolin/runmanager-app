from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
import tempfile
import os


async def generate_certificate(
    participant_name: str,
    event_title: str,
    event_date: str,
    location: str,
    distance_km: str,
    finish_time: str,
    absolute_place: int,
    bib_number: int,
) -> str:
    """Генерирует PDF сертификат и возвращает путь к файлу"""

    # Создаём временный файл
    tmp_file = tempfile.NamedTemporaryFile(
        suffix=".pdf", delete=False
    )
    path = tmp_file.name
    tmp_file.close()

    # Рисуем PDF
    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4

    # Заголовок
    c.setFont("Helvetica-Bold", 28)
    c.drawCentredString(width / 2, height - 4 * cm, "Certificate")

    # Название забега
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width / 2, height - 7 * cm, event_title)

    # Имя участника
    c.setFont("Helvetica", 18)
    c.drawCentredString(width / 2, height - 10 * cm, f"Runner: {participant_name}")

    # Детали
    c.setFont("Helvetica", 14)
    c.drawCentredString(width / 2, height - 13 * cm, f"Distance: {distance_km} km")
    c.drawCentredString(width / 2, height - 15 * cm, f"Date: {event_date}")
    c.drawCentredString(width / 2, height - 17 * cm, f"Place: {location}")

    # Результат
    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(width / 2, height - 20 * cm, f"Time: {finish_time}")
    c.drawCentredString(width / 2, height - 22 * cm, f"Absolute Place: {absolute_place}")
    c.drawCentredString(width / 2, height - 24 * cm, f"Number: #{bib_number}")

    c.save()
    return path


