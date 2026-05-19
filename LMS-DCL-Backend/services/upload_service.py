import os
import uuid
from datetime import datetime
from pathlib import Path

from fastapi import UploadFile

UPLOADS_DIR = Path(__file__).parent.parent / "uploads"
UPLOADS_DIR.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"}


def save_image_file(file: UploadFile, empcode: str) -> str:
    """Save the uploaded file to disk. Returns the filename stored on disk."""
    ext = Path(file.filename or "image.jpg").suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        ext = ".jpg"

    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    unique_id = uuid.uuid4().hex[:8]
    filename = f"{empcode}_{timestamp}_{unique_id}{ext}"
    dest = UPLOADS_DIR / filename

    content = file.file.read()
    dest.write_bytes(content)

    return filename
