"""PDF compression via PyMuPDF."""

from __future__ import annotations

import fitz


def compress_pdf(input_path: str, output_path: str, preset: str = "medium") -> str:
    """
  Save a copy with compression. Presets: low, medium, high.
  """
    levels = {
        "low": dict(garbage=2, deflate=True, clean=True),
        "medium": dict(garbage=4, deflate=True, clean=True),
        "high": dict(garbage=4, deflate=True, clean=True, deflate_images=True, deflate_fonts=True),
    }
    if preset not in levels:
        raise ValueError(f"Unknown preset: {preset}. Use: low, medium, high")

    doc = fitz.open(input_path)
    try:
        doc.save(output_path, **levels[preset])
    finally:
        doc.close()
    return output_path
