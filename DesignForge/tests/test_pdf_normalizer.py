
from app.normalization.pdf_normalizer import normalize_pdf_extraction


def sample_pdf_data():
    return {
        "source": {
            "filename": "sample.pdf",
            "page_count": 1,
            "metadata": {"title": "Sample Design"},
        },
        "pages": [
            {
                "page_number": 1,
                "dimensions": {
                    "width": 595.28,
                    "height": 841.89,
                    "unit": "pt",
                },
                "text_blocks": [
                    {
                        "bbox": [50, 50, 200, 80],
                        "lines": [
                            {
                                "bbox": [50, 50, 200, 80],
                                "spans": [
                                    {
                                        "text": "DesignForge",
                                        "bbox": [50, 50, 200, 80],
                                    }
                                ],
                            }
                        ],
                    }
                ],
                "images": [
                    {"bbox": [100, 100, 300, 250]}
                ],
                "drawings": [
                    {"bbox": [50, 300, 500, 400]}
                ],
            }
        ],
    }


def test_normalize_pdf_document():
    result = normalize_pdf_extraction(sample_pdf_data())

    assert result["schema_version"] == "1.0"
    assert result["document"]["title"] == "Sample Design"
    assert result["document"]["page_count"] == 1
    assert result["document"]["default_unit"] == "pt"


def test_normalize_pdf_elements():
    result = normalize_pdf_extraction(sample_pdf_data())

    elements = result["pages"][0]["elements"]

    assert len(elements) == 3
    assert [element["type"] for element in elements] == [
        "text",
        "image",
        "shape",
    ]


def test_normalize_pdf_page_dimensions():
    result = normalize_pdf_extraction(sample_pdf_data())

    page = result["pages"][0]

    assert page["orientation"] == "portrait"
    assert page["size"]["unit"] == "pt"
    assert page["size"]["width"] == 595.28
    assert page["size"]["height"] == 841.89


def test_normalize_pdf_element_bounds():
    result = normalize_pdf_extraction(sample_pdf_data())

    text_element = result["pages"][0]["elements"][0]

    assert text_element["bounds"] == {
        "x": 50.0,
        "y": 50.0,
        "width": 150.0,
        "height": 30.0,
    }


def test_normalize_pdf_generates_unique_ids():
    result = normalize_pdf_extraction(sample_pdf_data())

    elements = result["pages"][0]["elements"]
    ids = [element["id"] for element in elements]

    assert len(ids) == len(set(ids))
