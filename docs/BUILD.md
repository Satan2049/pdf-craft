# Building PDF Craft

## Run from source

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
python main.py
```

## Windows executable (PyInstaller)

### Prerequisites

- `assets/icon.ico` — used as the `.exe` icon (you already have this)
- `assets/logo.png` — bundled into the app via `PDFCraft.spec` (`datas`)

### Build steps

```powershell
cd D:\Projects\pdf-craft
.venv\Scripts\activate
pip install -r requirements.txt
.\build.bat
```

Output: `dist\PDFCraft.exe`

Test: `.\dist\PDFCraft.exe`

The build script runs `scripts/make_icon.py` only if `assets/icon.ico` is missing.

### Publish on GitHub

Source is pushed with git; the exe is **not** committed. Upload `dist\PDFCraft.exe` to a GitHub **Release**.

Full walkthrough: [RELEASE.md](RELEASE.md)

## System dependencies

| Feature | Requirement |
|---------|-------------|
| PDF → images | [Poppler](https://github.com/oschwartz10612/poppler-windows/releases) on `PATH` |
| Word → PDF | Windows + Microsoft Word |
| Drag & drop | `tkinterdnd2` (bundled via pip; uses native `tkdnd`) |

## macOS / Linux

PyInstaller builds are not automated in CI yet. On macOS/Linux:

```bash
pip install pyinstaller
python scripts/make_icon.py
pyinstaller PDFCraft.spec
```

Poppler is required for PDF→image conversion on all platforms.

## Troubleshooting

### `invalid command name "tkdnd::drop_target"`

CustomTkinter is not a `tkinter.BaseWidget`. PDF Craft loads `tkdnd` via `gui/dnd.py` on plain `tk.Frame` children. If drag-and-drop still fails, use **Open** in the editor panel.

### Large executable size

The bundle includes PyMuPDF, numpy (via pdf2docx), and OpenCV headless. Future releases may trim optional converters from the default build.
