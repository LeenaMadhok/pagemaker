
from pathlib import Path
from typing import Any


def _get_bounds(bbox: Any) -> dict[str, float]:
    """Convert a PDF bounding box into DesignForge bounds."""
    if isinstance(bbox, dict):
        x0 = bbox.get("x0", bbox.get("x", 0))
        y0 = bbox.get("y0", bbox.get("y", 0))
        x1 = bbox.get("x1", x0 + bbox.get("width", 0))
        y1 = bbox.get("y1", y0 + bbox.get("height", 0))
    elif isinstance(bbox, (list, tuple)) and len(bbox) >= 4:
        x0, y0, x1, y1 = bbox[:4]
    else:
        raise ValueError(f"Invalid PDF bounding box: {bbox}")

    return {
        "x": float(x0),
        "y": float(y0),
        "width": max(0.0, float(x1) - float(x0)),
        "height": max(0.0, float(y1) - float(y0)),
    }


def normalize_pdf_extraction(
    extracted_data: dict[str, Any],
) -> dict[str, Any]:
    """Convert PDF adapter output into DesignForge JSON v1.0."""

    source = extracted_data["source"]
    source_pages = extracted_data["pages"]

    metadata = source.get("metadata") or {}
    title = metadata.get("title") or Path(
        source["filename"]
    ).stem

    normalized_pages = []
    element_counter = 0

    for page_data in source_pages:
        dimensions = page_data["dimensions"]
        page_width = float(dimensions["width"])
        page_height = float(dimensions["height"])

        elements = []

        def add_element(element_type: str, bbox: Any) -> str:
            nonlocal element_counter

            element_counter += 1
            element_id = f"element_{element_counter}"

            elements.append({
                "id": element_id,
                "type": element_type,
                "bounds": _get_bounds(bbox),
            })

            return element_id

        # Extract text spans as individual editable text elements.
        for block in page_data.get("text_blocks", []):
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    text = span.get("text", "")

                    if not text.strip():
                        continue

                    bbox = span.get("bbox") or line.get("bbox") or block.get("bbox")
                    if bbox is not None:
                        add_element("text", bbox)

        # Map extracted images.
        for image_data in page_data.get("images", []):
            bbox = image_data.get("bbox")
            if bbox is not None:
                add_element("image", bbox)

        # Map PDF vector drawings to shape elements.
        for drawing in page_data.get("drawings", []):
            bbox = drawing.get("bbox")
            if bbox is not None:
                add_element("shape", bbox)

        normalized_pages.append({
            "page_number": int(page_data["page_number"]),
            "size": {
                "width": page_width,
                "height": page_height,
                "unit": "pt",
            },
            "orientation": (
                "landscape" if page_width > page_height else "portrait"
            ),
            "margins": {
                "top": 0,
                "bottom": 0,
                "left": 0,
                "right": 0,
            },
            "elements": elements,
        })

    return {
        "schema_version": "1.0",
        "document": {
            "title": title,
            "page_count": len(normalized_pages),
            "default_unit": "pt",
        },
        "pages": normalized_pages,
    }
