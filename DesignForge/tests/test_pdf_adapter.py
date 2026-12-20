import pymupdf
import pytest

from pathlib import Path

from app.adapters.pdf_adapter import PDFAdapter


def create_sample_pdf(file_path: Path):

    document = pymupdf.open()

    page = document.new_page(
        width=595,
        height=842
    )

    page.insert_text(
        (72, 100),
        "Welcome to DesignForge",
        fontsize=18,
        fontname="helv"
    )

    page.draw_rect(
        pymupdf.Rect(50, 150, 250, 250),
        color=(0, 0, 1),
        width=2
    )

    document.save(file_path)
    document.close()


def test_pdf_text_extraction(tmp_path):

    pdf_path = tmp_path / "sample.pdf"
    asset_dir = tmp_path / "assets"

    create_sample_pdf(pdf_path)

    adapter = PDFAdapter()

    result = adapter.extract(pdf_path, asset_dir)

    assert result["source"]["format"] == "pdf"
    assert result["source"]["page_count"] == 1

    page = result["pages"][0]

    assert page["page_number"] == 1
    assert page["dimensions"]["unit"] == "pt"

    extracted_text = " ".join(
        span["text"]
        for block in page["text_blocks"]
        for line in block["lines"]
        for span in line["spans"]
    )

    assert "Welcome to DesignForge" in extracted_text


def test_pdf_drawing_extraction(tmp_path):

    pdf_path = tmp_path / "sample.pdf"
    asset_dir = tmp_path / "assets"

    create_sample_pdf(pdf_path)

    adapter = PDFAdapter()

    result = adapter.extract(pdf_path, asset_dir)

    page = result["pages"][0]

    assert len(page["drawings"]) > 0


def test_pdf_file_not_found(tmp_path):

    adapter = PDFAdapter()

    with pytest.raises(FileNotFoundError):
        adapter.extract(
            tmp_path / "missing.pdf",
            tmp_path / "assets"
        )


def test_unsupported_file_format(tmp_path):

    file_path = tmp_path / "sample.txt"
    file_path.write_text("Testing")

    adapter = PDFAdapter()

    with pytest.raises(ValueError):
        adapter.extract(
            file_path,
            tmp_path / "assets"
        )