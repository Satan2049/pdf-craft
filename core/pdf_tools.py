"""PDF page operations using pypdf."""

from __future__ import annotations

import os
from typing import Iterable, Sequence

from pypdf import PdfReader, PdfWriter


def page_count(input_path: str) -> int:
    return len(PdfReader(input_path).pages)


def split_pdf(input_path: str, output_dir: str) -> str:
    """Split a PDF into one file per page."""
    os.makedirs(output_dir, exist_ok=True)
    reader = PdfReader(input_path)
    for i, page in enumerate(reader.pages):
        writer = PdfWriter()
        writer.add_page(page)
        output_file = os.path.join(output_dir, f"page_{i + 1}.pdf")
        with open(output_file, "wb") as f:
            writer.write(f)
    return output_dir


def merge_pdfs(pdf_list: Sequence[str], output_path: str) -> str:
    """Merge multiple PDFs into one file, in list order."""
    if not pdf_list:
        raise ValueError("Select at least one PDF to merge.")
    if not output_path:
        raise ValueError("Output path is required.")

    writer = PdfWriter()
    for pdf_path in pdf_list:
        reader = PdfReader(pdf_path)
        for page in reader.pages:
            writer.add_page(page)

    with open(output_path, "wb") as f:
        writer.write(f)
    return output_path


def extract_pages(input_path: str, output_path: str, page_numbers: Iterable[int]) -> str:
    """Extract 1-based page numbers into a new PDF."""
    if not output_path:
        raise ValueError("Output path is required.")

    reader = PdfReader(input_path)
    writer = PdfWriter()
    added = 0
    for num in page_numbers:
        idx = num - 1
        if 0 <= idx < len(reader.pages):
            writer.add_page(reader.pages[idx])
            added += 1

    if added == 0:
        raise ValueError("No valid pages were selected.")

    with open(output_path, "wb") as f:
        writer.write(f)
    return output_path


def delete_pages(input_path: str, output_path: str, delete_list: Iterable[int]) -> str:
    """Remove 1-based page numbers from a PDF."""
    if not output_path:
        raise ValueError("Output path is required.")

    to_delete = set(delete_list)
    reader = PdfReader(input_path)
    writer = PdfWriter()
    for i, page in enumerate(reader.pages, start=1):
        if i not in to_delete:
            writer.add_page(page)

    if len(writer.pages) == 0:
        raise ValueError("Cannot delete all pages.")

    with open(output_path, "wb") as f:
        writer.write(f)
    return output_path


def rotate_pages(
    input_path: str,
    output_path: str,
    direction: str = "right",
    page_numbers: Iterable[int] | None = None,
) -> str:
    """Rotate pages clockwise (right) or counter-clockwise (left)."""
    if not output_path:
        raise ValueError("Output path is required.")

    angle = 90 if direction == "right" else -90
    targets = set(page_numbers) if page_numbers is not None else None

    reader = PdfReader(input_path)
    writer = PdfWriter()
    for i, page in enumerate(reader.pages, start=1):
        if targets is None or i in targets:
            page.rotate(angle)
        writer.add_page(page)

    with open(output_path, "wb") as f:
        writer.write(f)
    return output_path


def reorder_pages(input_path: str, output_path: str, new_order: Sequence[int]) -> str:
    """Reorder pages using 1-based indices (must be a permutation of all pages)."""
    if not output_path:
        raise ValueError("Output path is required.")

    reader = PdfReader(input_path)
    total = len(reader.pages)
    if sorted(new_order) != list(range(1, total + 1)):
        raise ValueError(f"new_order must list each page from 1 to {total} exactly once.")

    writer = PdfWriter()
    for num in new_order:
        writer.add_page(reader.pages[num - 1])

    with open(output_path, "wb") as f:
        writer.write(f)
    return output_path


def encrypt_pdf(input_path: str, output_path: str, password: str) -> str:
    if not password:
        raise ValueError("Password is required.")
    if not output_path:
        raise ValueError("Output path is required.")

    reader = PdfReader(input_path)
    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    writer.encrypt(password)

    with open(output_path, "wb") as f:
        writer.write(f)
    return output_path


def decrypt_pdf(input_path: str, output_path: str, password: str) -> str:
    if not password:
        raise ValueError("Password is required.")
    if not output_path:
        raise ValueError("Output path is required.")

    reader = PdfReader(input_path)
    if reader.is_encrypted:
        if not reader.decrypt(password):
            raise ValueError("Incorrect password.")

    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)

    with open(output_path, "wb") as f:
        writer.write(f)
    return output_path
