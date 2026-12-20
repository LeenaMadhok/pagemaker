
import pytest

from app.normalization.schema_validator import validate_design_json
def test_valid_design_json():

    data = {
        "schema_version": "1.0",
        "document": {
            "title": "Sample Document",
            "page_count": 1,
            "default_unit": "pt"
        },
        "pages": [
            {
                "page_number": 1,
                "size": {
                    "width": 595.28,
                    "height": 841.89,
                    "unit": "pt"
                },
                "orientation": "portrait",
                "margins": {
                    "top": 36,
                    "bottom": 36,
                    "left": 36,
                    "right": 36
                },
                "elements": []
            }
        ]
    }

    validate_design_json(data)


def test_invalid_design_json():
    with pytest.raises(ValueError):
        validate_design_json({})
