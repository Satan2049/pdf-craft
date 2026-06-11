<p align="center">
  <img src="assets/logo.png" alt="PDF Craft logo" width="96">
</p>

<h1 align="center">PDF Craft</h1>

<p align="center">
  <strong>Free, offline desktop PDF editor for Windows</strong><br>
  Merge, split, annotate, convert, OCR — no subscription, no cloud upload.
</p>

<p align="center">
  <a href="https://github.com/Satan2049/pdf-craft/releases/latest"><img src="https://img.shields.io/github/v/release/Satan2049/pdf-craft?label=release" alt="Release"></a>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/python-3.10%2B-blue.svg" alt="Python 3.10+"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="MIT License"></a>
  <a href="https://github.com/Satan2049/pdf-craft/actions"><img src="https://img.shields.io/badge/CI-GitHub_Actions-blue" alt="CI"></a>
  <a href="docs/TRUST.md"><img src="https://img.shields.io/badge/verify-SHA256-orange" alt="SHA256"></a>
</p>

<p align="center">
  <a href="https://github.com/Satan2049/pdf-craft/releases/latest">Download</a> ·
  <a href="docs/index.html">Landing page</a> ·
  <a href="docs/TRUST.md">Trust & verification</a> ·
  <a href="CHANGELOG.md">Changelog</a> ·
  <a href="CONTRIBUTING.md">Contributing</a>
</p>

---

## Description

**PDF Craft** is an open-source PDF workstation built with Python and CustomTkinter. Edit pages in a visual editor, run batch tools from a side panel, convert formats, OCR scanned documents, and automate tasks from the CLI — all on your machine.

Your files never leave your computer. No account, no analytics, no internet required for core PDF work.

## Features

| Area | Capabilities |
|------|----------------|
| **Editor** | Thumbnails, fit-to-page, focus mode, annotations (highlight, rectangle, text), rotate/delete page, compress |
| **PDF Tools** | Split, merge, extract/delete pages, rotate all, encrypt/decrypt |
| **Convert** | PDF ↔ images, PDF ↔ Word (DOCX); Word → PDF on Windows |
| **OCR** | Searchable PDF from scans (Tesseract) |
| **Plugins** | Extend with Python scripts in `~/.pdf-craft/plugins/` |
| **CLI** | Scriptable commands for automation and CI |
| **UX (v1.2)** | Status bar, toasts, keyboard shortcuts, recent files, light/dark themes |

## Screenshots

<p align="center">
  <img src="assets/screenshots/light.png" alt="PDF Craft light mode" width="48%">
  <img src="assets/screenshots/dark.png" alt="PDF Craft dark mode" width="48%">
</p>

<p align="center">
  <img src="assets/screenshots/setting.png" alt="PDF Craft settings" width="48%">
</p>

## Demo

<p align="center">
  <img src="assets/screenshots/demo.gif" alt="PDF Craft demo" width="90%">
</p>

## Installation

### Windows (recommended)

1. Download **`PDFCraft.exe`** from the [latest release](https://github.com/Satan2049/pdf-craft/releases/latest).
2. Verify the [SHA256 checksum](docs/TRUST.md) in `SHA256.txt`.
3. Run the executable. No installer required.

### From source

```bash
git clone https://github.com/Satan2049/pdf-craft.git
cd pdf-craft
py -3.12 -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
python main.py
```

### Optional system tools

| Feature | Requirement |
|---------|-------------|
| OCR | [Tesseract](https://github.com/tesseract-ocr/tesseract) + `pip install pytesseract` |
| PDF → images | [Poppler](https://github.com/oschwartz10612/poppler-windows/releases) on `PATH` |
| Word → PDF | Windows + Microsoft Word |

Details: [docs/PLATFORMS.md](docs/PLATFORMS.md)

## Development

```bash
pip install -r requirements.txt
pip install ruff pytest
python main.py
python main.py cli --help
python -m unittest discover -s tests -v
ruff check .
```

Project layout:

```
pdf-craft/
├── main.py              # GUI entry
├── cli.py               # CLI entry
├── core/                # PDF logic (no UI imports)
├── gui/                 # CustomTkinter UI
├── tests/
├── assets/              # Logo, icon, screenshots
├── scripts/             # make_icon, generate-sha256
└── docs/
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

## Build

```powershell
.\.venv\Scripts\activate
.\build.bat
```

Output: `dist\PDFCraft.exe`

Generate release checksums:

```powershell
.\scripts\generate-sha256.ps1 -Version 1.2.0
```

Full guide: [docs/BUILD.md](docs/BUILD.md) · Release workflow: [docs/RELEASE.md](docs/RELEASE.md)

## Tech stack

| Layer | Technology |
|-------|------------|
| Language | Python 3.10+ |
| UI | [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) |
| PDF engine | [PyMuPDF](https://pymupdf.readthedocs.io/) (fitz) |
| PDF utilities | [pypdf](https://pypdf.readthedocs.io/) |
| Images | Pillow |
| OCR | pytesseract + Tesseract |
| Conversions | pdf2image, pdf2docx, docx2pdf |
| Packaging | PyInstaller |
| Lint / test | Ruff, unittest |

## Trust & releases

- Checksums: [SHA256.txt](SHA256.txt) · [docs/TRUST.md](docs/TRUST.md)
- v1.2.0 `PDFCraft.exe` SHA256: `E6F490453EE1B92093F4F15C0C4CA682F8CFB63C96B39EA85469F4DE3B019E9F`
- VirusTotal: [report](https://www.virustotal.com/gui/file/e6f490453ee1b92093f4f15c0c4ca682f8cfb63c96b39ea85469f4de3b019e9f?nocache=1) (unsigned PyInstaller builds may trigger heuristic false positives — verify hash first)

## License

MIT — see [LICENSE](LICENSE). Third-party notices: [NOTICE](NOTICE).

PyMuPDF is **AGPL-3.0**. Review licensing if you distribute commercial or closed-source builds.
