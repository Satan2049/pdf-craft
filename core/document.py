"""PyMuPDF document model for editing, preview, and save."""

from __future__ import annotations

import fitz
from PIL import Image


class PdfDocument:
    """Editable PDF held in memory via PyMuPDF."""

    THUMB_WIDTH = 76

    def __init__(self):
        self._doc: fitz.Document | None = None
        self._path: str | None = None
        self._modified = False

    @property
    def path(self) -> str | None:
        return self._path

    @property
    def page_count(self) -> int:
        return len(self._doc) if self._doc else 0

    @property
    def modified(self) -> bool:
        return self._modified

    def open(self, pdf_path: str) -> int:
        self.close()
        self._doc = fitz.open(pdf_path)
        self._path = pdf_path
        self._modified = False
        return self.page_count

    def close(self) -> None:
        if self._doc is not None:
            self._doc.close()
        self._doc = None
        self._path = None
        self._modified = False

    def get_page(self, page_index: int) -> fitz.Page:
        if self._doc is None:
            raise ValueError("No PDF is open")
        if page_index < 0 or page_index >= len(self._doc):
            raise IndexError(f"Page {page_index + 1} is out of range")
        return self._doc[page_index]

    def move_page(self, from_index: int, to_index: int) -> None:
        if self._doc is None:
            raise ValueError("No PDF is open")
        if from_index == to_index:
            return
        self._doc.move_page(from_index, to_index)
        self._modified = True

    def delete_pages(self, page_indices: list[int]) -> None:
        if not page_indices:
            return
        if self._doc is None:
            raise ValueError("No PDF is open")
        for idx in sorted(set(page_indices), reverse=True):
            if 0 <= idx < len(self._doc):
                self._doc.delete_page(idx)
        if self.page_count == 0:
            raise ValueError("Cannot delete all pages.")
        self._modified = True

    def rotate_pages(self, page_indices: list[int], direction: str) -> None:
        delta = 90 if direction == "right" else -90
        for idx in page_indices:
            page = self.get_page(idx)
            page.set_rotation(page.rotation + delta)
        self._modified = True

    def crop_page(self, page_index: int, crop_rect: fitz.Rect) -> None:
        page = self.get_page(page_index)
        if crop_rect.is_empty or crop_rect.width < 2 or crop_rect.height < 2:
            raise ValueError("Crop area is too small.")
        page.set_cropbox(crop_rect)
        self._modified = True

    def save(self, output_path: str | None = None, *, compress: bool = False) -> str:
        if self._doc is None:
            raise ValueError("No PDF is open")
        path = output_path or self._path
        if not path:
            raise ValueError("Output path is required.")

        kwargs: dict = {}
        if compress:
            kwargs = dict(garbage=4, deflate=True, clean=True)

        self._doc.save(path, **kwargs)
        self._path = path
        self._modified = False
        return path

    def render_page_pil(self, page_index: int, zoom: float = 1.0) -> Image.Image:
        page = self.get_page(page_index)
        matrix = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=matrix, alpha=False)
        return Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

    def page_dimensions(self, page_index: int) -> tuple[float, float]:
        """Page width and height in PDF points (rotation applied)."""
        rect = self.get_page(page_index).rect
        return rect.width, rect.height

    @staticmethod
    def fit_zoom(page_width: float, page_height: float, view_width: int, view_height: int, margin: int = 12) -> float:
        if page_width <= 0 or page_height <= 0 or view_width <= margin or view_height <= margin:
            return 1.0
        zw = (view_width - margin * 2) / page_width
        zh = (view_height - margin * 2) / page_height
        return max(0.25, min(3.0, min(zw, zh)))

    def render_thumbnail_pil(self, page_index: int) -> Image.Image:
        page = self.get_page(page_index)
        scale = self.THUMB_WIDTH / max(page.rect.width, 1)
        matrix = fitz.Matrix(scale, scale)
        pix = page.get_pixmap(matrix=matrix, alpha=False)
        return Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

    @staticmethod
    def canvas_rect_to_pdf(
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        canvas_w: float,
        canvas_h: float,
        page: fitz.Page,
    ) -> fitz.Rect:
        """Map canvas coordinates (top-left origin) to PDF page coordinates."""
        pr = page.rect
        left = min(x0, x1)
        right = max(x0, x1)
        top = min(y0, y1)
        bottom = max(y0, y1)

        pdf_x0 = pr.x0 + (left / canvas_w) * pr.width
        pdf_x1 = pr.x0 + (right / canvas_w) * pr.width
        pdf_y1 = pr.y0 + (top / canvas_h) * pr.height
        pdf_y0 = pr.y0 + (bottom / canvas_h) * pr.height
        return fitz.Rect(pdf_x0, pdf_y0, pdf_x1, pdf_y1)
