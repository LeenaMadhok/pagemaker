from pathlib import Path
from typing import Any

import pymupdf

from app.adapters.base import DocumentAdapter


def _to_jsonable(value):
    if isinstance(value, pymupdf.Rect):
        return [value.x0, value.y0, value.x1, value.y1]

    if isinstance(value, pymupdf.Point):
        return [value.x, value.y]

    if isinstance(value, pymupdf.Quad):
        return [_to_jsonable(point) for point in value]

    if isinstance(value, (tuple, list)):
        return [_to_jsonable(item) for item in value]

    if isinstance(value, (str, int, float, bool)) or value is None:
        return value

    return str(value)

class PDFAdapter(DocumentAdapter):

    def extract(
        self,
        file_path: Path,
        asset_dir: Path
    ) -> dict[str, Any]:

        file_path = Path(file_path)
        asset_dir = Path(asset_dir)

        if not file_path.exists():
            raise FileNotFoundError(
                f"PDF file not found: {file_path}"
            )

        if file_path.suffix.lower() != ".pdf":
            raise ValueError("Only PDF files are supported.")

        asset_dir.mkdir(parents=True, exist_ok=True)

        try:
            document = pymupdf.open(file_path)

            if document.needs_pass:
                document.close()
                raise ValueError(
                    "Password-protected PDFs are not supported."
                )

            if document.page_count == 0:
                document.close()
                raise ValueError("PDF contains no pages.")

            result = {
                "source": {
                    "filename": file_path.name,
                    "format": "pdf",
                    "page_count": document.page_count,
                    "metadata": document.metadata or {}
                },
                "pages": []
            }

            for page_index, page in enumerate(document):

                page_number = page_index + 1

                page_data = {
                    "page_number": page_number,
                    "dimensions": {
                        "width": page.rect.width,
                        "height": page.rect.height,
                        "unit": "pt"
                    },
                    "rotation": page.rotation,
                    "text_blocks": [],
                    "images": [],
                    "drawings": []
                }

                # 1. Extract text and formatting
                text_data = page.get_text("dict", sort=True)

                for block_index, block in enumerate(
                    text_data["blocks"]
                ):

                    if block.get("type") != 0:
                        continue

                    text_block = {
                        "block_id": f"p{page_number}_b{block_index}",
                        "bbox": list(block["bbox"]),
                        "lines": []
                    }

                    for line_index, line in enumerate(
                        block.get("lines", [])
                    ):

                        line_data = {
                            "bbox": list(line["bbox"]),
                            "spans": []
                        }

                        for span in line.get("spans", []):

                            line_data["spans"].append({
                                "text": span["text"],
                                "font": span["font"],
                                "font_size": span["size"],
                                "font_flags": span["flags"],
                                "color": span["color"],
                                "bbox": list(span["bbox"])
                            })

                        text_block["lines"].append(line_data)

                    page_data["text_blocks"].append(text_block)

                # 2. Extract images and their positions
                image_counter = 0

                for image_info in page.get_images(full=True):

                    xref = image_info[0]

                    image_rects = page.get_image_rects(xref)

                    if not image_rects:
                        continue

                    extracted_image = document.extract_image(xref)

                    extension = extracted_image["ext"]

                    image_counter += 1

                    image_name = (
                        f"page_{page_number}_"
                        f"image_{image_counter}.{extension}"
                    )

                    image_path = asset_dir / image_name

                    image_path.write_bytes(
                        extracted_image["image"]
                    )

                    for placement_index, rect in enumerate(
                        image_rects
                    ):

                        page_data["images"].append({
                            "image_id": (
                                f"p{page_number}_img{image_counter}_"
                                f"{placement_index + 1}"
                            ),
                            "asset": image_name,
                            "bbox": list(rect),
                            "width": extracted_image["width"],
                            "height": extracted_image["height"],
                            "extension": extension
                        })

                # 3. Extract vector drawings
                for drawing_index, drawing in enumerate(
                    page.get_drawings()
                ):

                    page_data["drawings"].append({
                        "drawing_id": (
                            f"p{page_number}_d{drawing_index}"
                        ),
                        "bbox": list(drawing["rect"]),
                        "type": drawing["type"],
                        "color": drawing["color"],
                        "fill": drawing["fill"],
                        "width": drawing["width"],
                        "items": [
                            {
                                "type": item[0],
                                "geometry": _to_jsonable(item[1:])
                            }
                            for item in drawing["items"]
                        ]
                    })

                result["pages"].append(page_data)

            document.close()

            return result

        except Exception:
            raise