# PDF Craft

Free, offline desktop PDF editor — merge, split, annotate, convert, OCR, and more. Built with Python and CustomTkinter.

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)

## Features

- **Editor** — resizable tools/PDF split, thumbnails, fit-to-page, focus mode, F11 fullscreen
- **Annotations** — highlight, rectangle, text notes
- **PDF Tools** — split, merge, extract/delete, rotate, encrypt/decrypt
- **Convert** — PDF ↔ images, PDF ↔ Word (DOCX); Word → PDF on Windows
- **OCR** — make scanned PDFs searchable (Tesseract)
- **Plugins** — extend with Python scripts in `~/.pdf-craft/plugins/`
- **CLI** — scriptable commands: `python main.py cli --help`
- **Settings** — theme, zoom, panel width (`~/.pdf-craft/settings.json`)

## Quick start

```bash
git clone https://github.com/Satan2049/pdf-craft.git
cd pdf-craft
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
python main.py
```

## CLI

```bash
python main.py cli merge a.pdf b.pdf -o out.pdf
python main.py cli encrypt -i doc.pdf -o locked.pdf --password secret
```

See [docs/CLI.md](docs/CLI.md).

## Optional dependencies

| Feature | Install |
|---------|---------|
| OCR | [Tesseract](https://github.com/tesseract-ocr/tesseract) + `pip install pytesseract` |
| PDF → images | [Poppler](https://github.com/oschwartz10612/poppler-windows/releases) on `PATH` |
| Word → PDF | Windows + Microsoft Word |

Details: [docs/PLATFORMS.md](docs/PLATFORMS.md), [docs/BUILD.md](docs/BUILD.md).

## Download (Windows)

After you publish a release: **[Latest release](https://github.com/YOUR_USERNAME/pdf-craft/releases/latest)** — download `PDFCraft.exe`.

## Build Windows `.exe`

```powershell
.venv\Scripts\activate
.\build.bat
```

Output: `dist\PDFCraft.exe`. See [docs/BUILD.md](docs/BUILD.md) and [docs/RELEASE.md](docs/RELEASE.md) for GitHub Releases.

## Project layout

```
pdf-craft/
├── main.py          # GUI entry (use `main.py cli` for CLI)
├── cli.py           # Command-line tools
├── core/            # PDF logic
├── gui/             # CustomTkinter UI
├── tests/
└── docs/
```

## Development

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
```

See [CONTRIBUTING.md](CONTRIBUTING.md).

## Documentation

- [Project plan](docs/PROJECT_PLAN.md)
- [CLI reference](docs/CLI.md)
- [Plugins](docs/PLUGINS.md)
- [Build guide](docs/BUILD.md)

## License

MIT — see [LICENSE](LICENSE). Third-party notices: [NOTICE](NOTICE).

PyMuPDF is AGPL — review licensing if you distribute commercial builds.
