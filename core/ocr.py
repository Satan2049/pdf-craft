"""OCR: add searchable text layer using Tesseract."""

from __future__ import annotations

import shutil

import fitz


def tesseract_available() -> bool:
    if not shutil.which("tesseract"):
        return False
    try:
        import pytesseract

        pytesseract.get_tesseract_version()
        return True
    except Exception:
        return False


def ocr_pdf(
    input_path: str,
    output_path: str,
    *,
    lang: str = "eng",
    dpi: int = 200,
) -> str:
    """
    Create a searchable PDF by running OCR on each page.
    Requires Tesseract on PATH, Poppler (pdf2image), and pytesseract.
    """
    if not tesseract_available():
        raise RuntimeError(
            "Tesseract OCR is not available. Install Tesseract and: pip install pytesseract"
        )

    from pdf2image import convert_from_path
    import pytesseract

    images = convert_from_path(input_path, dpi=dpi)
    if not images:
        raise ValueError("No pages found in PDF.")

    src = fitz.open(input_path)
    out = fitz.open()

    try:
        for i, pil_img in enumerate(images):
            if i < len(src):
                out.insert_pdf(src, from_page=i, to_page=-1)
                page = out[-1]
            else:
                page = out.new_page(width=pil_img.width, height=pil_img.height)

            pr = page.rect
            sx = pr.width / max(pil_img.width, 1)
            sy = pr.height / max(pil_img.height, 1)

            data = pytesseract.image_to_data(pil_img, lang=lang, output_type=pytesseract.Output.DICT)
            for j, word in enumerate(data["text"]):
                text = (word or "").strip()
                if not text:
                    continue
                try:
                    conf = int(data["conf"][j])
                except (ValueError, TypeError):
                    conf = -1
                if conf < 0:
                    continue

                x = data["left"][j] * sx
                y = data["top"][j] * sy
                w = data["width"][j] * sx
                h = data["height"][j] * sy
                rect = fitz.Rect(x, y, x + w, y + h)
                fontsize = max(6, min(14, h * 0.8))
                page.insert_textbox(
                    rect,
                    text,
                    fontsize=fontsize,
                    render_mode=3,
                )

        out.save(output_path, garbage=4, deflate=True)
    finally:
        out.close()
        src.close()

    return output_path
