"""File parser routing: text extraction, scan detection, docx, images."""

import io

import pymupdf as fitz
import pytest
from docx import Document

from app.services.file_parser import (
    ParsedFile,
    UnsupportedFileTypeError,
    parse_file,
)


def _make_text_pdf() -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    lines = [
        "Python Developer Resume",
        "",
        "Skills: Python, FastAPI, MySQL",
        "Experience: 4 years backend development",
        "Education: Bachelor of Computer Science",
    ]
    page.insert_text((72, 72), "\n".join(lines))
    return doc.tobytes()


def _make_scanned_pdf() -> bytes:
    # A PDF whose only content is an image -> no text layer -> vision route.
    doc = fitz.open()
    page = doc.new_page()
    pix = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 50, 50))
    pix.clear_with(200)
    page.insert_image(fitz.Rect(0, 0, 50, 50), stream=pix.tobytes("png"))
    return doc.tobytes()


def _make_docx() -> bytes:
    doc = Document()
    doc.add_paragraph("Python Developer Resume")
    doc.add_paragraph("Skills: Python, FastAPI")
    table = doc.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "学校"
    table.rows[0].cells[1].text = "示例大学"
    buffer = io.BytesIO()
    doc.save(buffer)
    return buffer.getvalue()


def _make_png() -> bytes:
    pix = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 40, 40))
    pix.clear_with(255)
    return pix.tobytes("png")


def test_text_pdf_routes_to_text():
    parsed = parse_file("resume.pdf", _make_text_pdf())
    assert isinstance(parsed, ParsedFile)
    assert parsed.kind == "text"
    assert "Python" in parsed.text


def test_scanned_pdf_routes_to_image():
    parsed = parse_file("scanned.pdf", _make_scanned_pdf())
    assert parsed.kind == "image"
    assert parsed.images
    assert parsed.images[0][0] == "image/png"


def test_docx_extracts_text_and_tables():
    parsed = parse_file("resume.docx", _make_docx())
    assert parsed.kind == "text"
    assert "FastAPI" in parsed.text
    assert "示例大学" in parsed.text  # table cell content


def test_image_routes_to_image():
    parsed = parse_file("photo.png", _make_png())
    assert parsed.kind == "image"
    assert len(parsed.images) == 1
    assert parsed.images[0][0] == "image/png"


def test_jpg_mime():
    parsed = parse_file("photo.jpg", _make_png())
    assert parsed.images[0][0] == "image/jpeg"


def test_unsupported_extension():
    with pytest.raises(UnsupportedFileTypeError):
        parse_file("resume.txt", b"hello world")
