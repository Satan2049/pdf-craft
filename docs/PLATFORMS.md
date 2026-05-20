# Platform notes

## Word ↔ PDF

| Feature | Windows | macOS | Linux |
|---------|---------|-------|-------|
| PDF → Word (DOCX) | Yes | Yes | Yes |
| Word → PDF | Yes (Microsoft Word required) | No | No |

Word → PDF uses `docx2pdf`, which automates Microsoft Word on Windows only. On other platforms the **Word to PDF** button is hidden.

## PDF → images

Requires **Poppler** utilities on your system `PATH`. See [BUILD.md](BUILD.md).

## Drag and drop

Supported on Windows when `tkinterdnd2` loads correctly. If it fails, use **Open** in the editor panel.

## OCR

Requires **Tesseract** on `PATH`, **Poppler** (for pdf2image), and `pip install pytesseract`.
