import shutil
import os


CERTIFICATES_DIR = "./certificates"


async def save_certificate(
    pdf_path: str,
    event_id: int,
    bib_number: int,
) -> str:
    """
    Сохраняет PDF и возвращает URL.
    В проде здесь был бы S3 или другое объектное хранилище.
    """
    os.makedirs(f"{CERTIFICATES_DIR}/{event_id}", exist_ok=True)

    filename = f"certificate_{bib_number}.pdf"
    dest_path = f"{CERTIFICATES_DIR}/{event_id}/{filename}"

    shutil.move(pdf_path, dest_path)

    # В проде это был бы реальный URL типа https://s3.amazonaws.com/...
    return f"/certificates/{event_id}/{filename}"