"""Format conversion helpers (images, Word)."""

from __future__ import annotations

import os
import sys
from typing import Sequence

from pdf2image import convert_from_path
from PIL import Image


def pdf_to_images(pdf_file: str, output_folder: str, fmt: str = "png") -> list[str]:
    """Export each PDF page as an image file. Requires Poppler on PATH."""
    os.makedirs(output_folder, exist_ok=True)
    images = convert_from_path(pdf_file)
    paths: list[str] = []
    ext = fmt.lower().lstrip(".")
    for i, img in enumerate(images):
        out_path = os.path.join(output_folder, f"page_{i + 1}.{ext}")
        img.save(out_path)
        paths.append(out_path)
    return paths


def images_to_pdf(image_paths: Sequence[str], output_file: str) -> str:
    """Combine image files into a single PDF."""
    if not image_paths:
        raise ValueError("At least one image is required")

    image_list = [Image.open(p).convert("RGB") for p in image_paths]
    first, *rest = image_list
    first.save(output_file, save_all=True, append_images=rest)
    for img in image_list:
        img.close()
    return output_file


def word_to_pdf(word_file: str, output_file: str) -> str:
    """Convert DOCX to PDF. Windows only; requires Microsoft Word."""
    if sys.platform != "win32":
        raise OSError("Word to PDF conversion is only supported on Windows with Microsoft Word installed.")

    from docx2pdf import convert

    convert(word_file, output_file)
    return output_file


def pdf_to_word(pdf_file: str, output_file: str) -> str:
    """Convert PDF to DOCX (layout-based; best for text PDFs)."""
    from pdf2docx import Converter

    cv = Converter(pdf_file)
    try:
        cv.convert(output_file)
    finally:
        cv.close()
    return output_file
