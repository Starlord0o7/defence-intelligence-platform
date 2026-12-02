"""Page-aware text extraction for PDF and TXT files."""
from pathlib import Path

import pymupdf

SUPPORTED_EXTENSIONS = {".pdf", ".txt"}


def extract_pages(file_path: str) -> list[dict]:
    """Return [{"page": 1, "text": "..."}, ...] (page numbers start at 1).

    PDF: one entry per page, so page numbers are real.
    TXT: one entry per form-feed separated section; a normal file is page 1.
    Pages with no readable text are skipped (e.g. scanned images).
    Raises ValueError for unsupported, empty, corrupted, or encrypted documents.
    """
    path = Path(file_path)

    if not path.exists():
        raise ValueError(f"File not found: {path.name}")

    if path.stat().st_size == 0:
        raise ValueError("Uploaded file is empty (0 bytes).")

    extension = path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError("Only PDF and TXT files are supported.")

    pages = []

    if extension == ".pdf":
        try:
            with pymupdf.open(path) as document:
                if document.is_encrypted:
                    raise ValueError("Password-protected or encrypted PDFs are not supported.")

                for number, page in enumerate(document, start=1):
                    pages.append({"page": number, "text": page.get_text()})
        except pymupdf.FileDataError:
            raise ValueError("Corrupted or unreadable PDF document.")
        except Exception as err:
            if isinstance(err, ValueError):
                raise
            raise ValueError(f"Could not read PDF document: {err}")
    else:
        raw = _read_text_file(path)
        for number, section in enumerate(raw.split("\f"), start=1):
            pages.append({"page": number, "text": section})

    pages = [p for p in pages if p["text"].strip()]

    if not pages:
        raise ValueError(
            "No readable text found in the document. "
            "Scanned PDFs need OCR, which is not supported yet."
        )

    return pages


def _read_text_file(path: Path) -> str:
    """Read a TXT file, tolerating a BOM and non-UTF-8 encodings."""
    data = path.read_bytes()
    for encoding in ("utf-8-sig", "utf-16", "cp1252", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")
