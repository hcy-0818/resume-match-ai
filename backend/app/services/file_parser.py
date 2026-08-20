"""Resume file parsing.

Text-based files (PDF with text layer, DOCX) are extracted to text and
handled by the text LLM. Image files and scanned PDFs are passed to the
vision LLM as rendered images.
"""

import io
from dataclasses import dataclass, field
from pathlib import Path

import pymupdf as fitz
from docx import Document

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".png", ".jpg", ".jpeg"}
# Below this many characters a PDF is treated as a scanned document.
MIN_TEXT_CHARS = 50
# At most N pages are rendered and sent to the vision model.
MAX_IMAGE_PAGES = 3
RENDER_ZOOM = 2.0


class UnsupportedFileTypeError(ValueError):
    pass


@dataclass
class ParsedFile:
    kind: str  # "text" | "image"
    text: str = ""
    # (mime, bytes) pairs for the vision route
    images: list[tuple[str, bytes]] = field(default_factory=list)


def _ext_from(filename: str) -> str:
    return Path(filename).suffix.lower()


def _pdf_text(data: bytes) -> str:
    with fitz.open(stream=data, filetype="pdf") as doc:
        return "\n".join(page.get_text() for page in doc)


def _pdf_images(data: bytes) -> list[tuple[str, bytes]]:
    images: list[tuple[str, bytes]] = []
    with fitz.open(stream=data, filetype="pdf") as doc:
        for page in doc[:MAX_IMAGE_PAGES]:
            pix = page.get_pixmap(matrix=fitz.Matrix(RENDER_ZOOM, RENDER_ZOOM))
            images.append(("image/png", pix.tobytes("png")))
    return images


def _parse_pdf(data: bytes) -> ParsedFile:
    text = _pdf_text(data)
    if len(text.strip()) >= MIN_TEXT_CHARS:
        return ParsedFile(kind="text", text=text)
    return ParsedFile(kind="image", images=_pdf_images(data))


def _parse_docx(data: bytes) -> ParsedFile:
    doc = Document(io.BytesIO(data))
    parts = [p.text for p in doc.paragraphs]
    for table in doc.tables:
        for row in table.rows:
            parts.append(" | ".join(cell.text.strip() for cell in row.cells))
    return ParsedFile(kind="text", text="\n".join(parts))


def parse_file(filename: str, data: bytes) -> ParsedFile:
    """Route the uploaded file to the right parser."""
    ext = _ext_from(filename)
    if ext == ".pdf":
        return _parse_pdf(data)
    if ext == ".docx":
        return _parse_docx(data)
    if ext in {".png", ".jpg", ".jpeg"}:
        mime = "image/jpeg" if ext == ".jpg" or ext == ".jpeg" else "image/png"
        return ParsedFile(kind="image", images=[(mime, data)])
    raise UnsupportedFileTypeError(f"unsupported file type: {ext or 'unknown'}")
