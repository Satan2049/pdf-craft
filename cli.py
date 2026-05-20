"""PDF Craft command-line interface."""

from __future__ import annotations

import argparse
import sys


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pdfcraft",
        description="PDF Craft — offline PDF tools (CLI)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("split", help="Split PDF into one file per page")
    p.add_argument("-i", "--input", required=True)
    p.add_argument("-o", "--output-dir", required=True)

    p = sub.add_parser("merge", help="Merge PDFs")
    p.add_argument("inputs", nargs="+")
    p.add_argument("-o", "--output", required=True)

    p = sub.add_parser("extract", help="Extract pages (1-based)")
    p.add_argument("-i", "--input", required=True)
    p.add_argument("-o", "--output", required=True)
    p.add_argument("-p", "--pages", required=True, help="e.g. 1,3,5")

    p = sub.add_parser("delete", help="Delete pages (1-based)")
    p.add_argument("-i", "--input", required=True)
    p.add_argument("-o", "--output", required=True)
    p.add_argument("-p", "--pages", required=True)

    p = sub.add_parser("rotate", help="Rotate all pages")
    p.add_argument("-i", "--input", required=True)
    p.add_argument("-o", "--output", required=True)
    p.add_argument("-d", "--direction", choices=("left", "right"), default="right")

    p = sub.add_parser("reorder", help="Reorder pages (1-based permutation)")
    p.add_argument("-i", "--input", required=True)
    p.add_argument("-o", "--output", required=True)
    p.add_argument("-p", "--order", required=True, help="e.g. 3,1,2")

    p = sub.add_parser("compress", help="Save compressed copy")
    p.add_argument("-i", "--input", required=True)
    p.add_argument("-o", "--output", required=True)
    p.add_argument("--preset", choices=("low", "medium", "high"), default="medium")

    p = sub.add_parser("encrypt", help="Password-protect PDF")
    p.add_argument("-i", "--input", required=True)
    p.add_argument("-o", "--output", required=True)
    p.add_argument("--password", required=True)

    p = sub.add_parser("decrypt", help="Remove password from PDF")
    p.add_argument("-i", "--input", required=True)
    p.add_argument("-o", "--output", required=True)
    p.add_argument("--password", required=True)

    p = sub.add_parser("ocr", help="OCR to searchable PDF")
    p.add_argument("-i", "--input", required=True)
    p.add_argument("-o", "--output", required=True)
    p.add_argument("--lang", default="eng")
    p.add_argument("--dpi", type=int, default=200)

    p = sub.add_parser("pdf2images", help="Export pages as PNG")
    p.add_argument("-i", "--input", required=True)
    p.add_argument("-o", "--output-dir", required=True)

    p = sub.add_parser("images2pdf", help="Combine images into PDF")
    p.add_argument("images", nargs="+")
    p.add_argument("-o", "--output", required=True)

    p = sub.add_parser("pdf2word", help="PDF to DOCX")
    p.add_argument("-i", "--input", required=True)
    p.add_argument("-o", "--output", required=True)

    return parser


def _parse_page_list(text: str) -> list[int]:
    return [int(x.strip()) for x in text.split(",") if x.strip()]


def run(args: argparse.Namespace) -> int:
    from core import compress, converters, ocr, pdf_tools

    cmd = args.command

    if cmd == "split":
        pdf_tools.split_pdf(args.input, args.output_dir)
    elif cmd == "merge":
        pdf_tools.merge_pdfs(args.inputs, args.output)
    elif cmd == "extract":
        pdf_tools.extract_pages(args.input, args.output, _parse_page_list(args.pages))
    elif cmd == "delete":
        pdf_tools.delete_pages(args.input, args.output, _parse_page_list(args.pages))
    elif cmd == "rotate":
        pdf_tools.rotate_pages(args.input, args.output, direction=args.direction)
    elif cmd == "reorder":
        pdf_tools.reorder_pages(args.input, args.output, _parse_page_list(args.order))
    elif cmd == "compress":
        compress.compress_pdf(args.input, args.output, preset=args.preset)
    elif cmd == "encrypt":
        pdf_tools.encrypt_pdf(args.input, args.output, args.password)
    elif cmd == "decrypt":
        pdf_tools.decrypt_pdf(args.input, args.output, args.password)
    elif cmd == "ocr":
        ocr.ocr_pdf(args.input, args.output, lang=args.lang, dpi=args.dpi)
    elif cmd == "pdf2images":
        converters.pdf_to_images(args.input, args.output_dir)
    elif cmd == "images2pdf":
        converters.images_to_pdf(args.images, args.output)
    elif cmd == "pdf2word":
        converters.pdf_to_word(args.input, args.output)
    else:
        raise SystemExit(f"Unknown command: {cmd}")

    print(f"Done: {cmd}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return run(args)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
