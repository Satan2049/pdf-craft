"""PDF annotations via PyMuPDF."""

from __future__ import annotations

import fitz


def add_highlight(page: fitz.Page, rect: fitz.Rect) -> None:
    annot = page.add_highlight_annot(rect)
    annot.set_colors(stroke=(1, 1, 0))
    annot.update()


def add_rectangle(page: fitz.Page, rect: fitz.Rect) -> None:
    annot = page.add_rect_annot(rect)
    annot.set_border(width=1.5)
    annot.set_colors(stroke=(0.9, 0.2, 0.2))
    annot.update()


def add_text_note(page: fitz.Page, rect: fitz.Rect, text: str) -> None:
    if not text.strip():
        raise ValueError("Text cannot be empty.")
    annot = page.add_freetext_annot(
        rect,
        text,
        fontsize=11,
        fontname="helv",
        text_color=(0, 0, 0),
        fill_color=(1, 1, 0.85),
    )
    annot.update()
