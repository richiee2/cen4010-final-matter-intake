import hashlib
import uuid
from datetime import datetime, timezone
from pathlib import Path
from io import BytesIO

from pypdf import PdfReader

MAX_FILE_SIZE = 5 * 1024 * 1024
ALLOWED_TYPES = {".txt", ".pdf"}


def register_document(filename, content, matter_id):
    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_TYPES:
        raise ValueError("Unsupported document type.")

    if not content:
        raise ValueError("Document is empty.")

    if len(content) > MAX_FILE_SIZE:
        raise ValueError("Document exceeds the 5 MB limit.")

    if extension == ".pdf":
        reader = PdfReader(BytesIO(content))

        if len(reader.pages) > 20:
            raise ValueError("PDF exceeds the 20-page limit.")

        pages = [
            page.extract_text() or ""
            for page in reader.pages
        ]
    else:
        pages = [content.decode("utf-8")]

    if not any(page.strip() for page in pages):
        raise ValueError("No readable document text found.")

    return {
        "document_id": str(uuid.uuid4()),
        "matter_id": matter_id,
        "filename": Path(filename).name,
        "checksum": hashlib.sha256(content).hexdigest(),
        "registered_at": datetime.now(timezone.utc).isoformat(),
        "page_count": len(pages),
        "pages": pages,
    }
