import uuid
from pathlib import Path

UPLOAD_DIR = Path("uploads")
MAX_PREUVE_SIZE = 5 * 1024 * 1024   # 5 MB

def save_file(content: bytes, extension: str) -> str:
    """Write the bytes under uploads/ with a random uuid name and return the path."""
    UPLOAD_DIR.mkdir(exist_ok=True)
    path = UPLOAD_DIR / f"{uuid.uuid4()}{extension}"
    path.write_bytes(content)
    return str(path)

def delete_file(path: str) -> None:
    Path(path).unlink(missing_ok=True)
