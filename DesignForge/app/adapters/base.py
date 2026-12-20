from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any


class DocumentAdapter(ABC):
    """
    Common interface for all document adapters.

    Future implementations:
    - PDFAdapter
    - DOCXAdapter
    - XLSXAdapter
    """

    @abstractmethod
    def extract(
        self,
        file_path: Path,
        asset_dir: Path
    ) -> dict[str, Any]:
        """
        Extract raw document content and layout information.

        Returns:
            Dictionary containing extracted document data.
        """
        pass