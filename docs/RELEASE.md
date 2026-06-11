# Releasing PDF Craft on GitHub

This explains the usual workflow: **source code lives in the repo**, the **`.exe` is attached to a Release** (not committed to git).

```
┌─────────────────┐     git push      ┌──────────────────┐
│  Your PC        │ ────────────────► │  GitHub repo     │
│  (source code)  │                   │  (main branch)   │
└────────┬────────┘                   └──────────────────┘
         │
         │  build.bat (local)
         ▼
┌─────────────────┐     upload        ┌──────────────────┐
│  dist/          │ ────────────────► │  GitHub Release  │
│  PDFCraft.exe   │   (tag v1.0.0)    │  (download link) │
└─────────────────┘                   └──────────────────┘
```

`dist/` and `build/` are in `.gitignore` — users download the exe from **Releases**, not from the source tree.

---

## 1. Build the Windows `.exe` (PyInstaller)

### One-time setup

```powershell
cd D:\Projects\pdf-craft
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### Build

```powershell
.\build.bat
```

When it finishes, you should have:

```
dist\PDFCraft.exe
```

Generate checksums for the release page:

```powershell
.\scripts\generate-sha256.ps1 -Version 1.2.0
```

Attach `SHA256.txt` to the GitHub Release. Users verify with [docs/TRUST.md](TRUST.md).

### What the build uses

| File | Role |
|------|------|
| `assets/icon.ico` | Windows app icon (taskbar, shortcut, exe icon) |
| `assets/logo.png` | Bundled inside the exe under `assets/` (for in-app use if you reference it) |
| `PDFCraft.spec` | PyInstaller config (one-file, no console, bundles `assets/`) |

`build.bat` only runs `scripts/make_icon.py` if `icon.ico` is **missing** — with your icon in place, it keeps your file.

### Test the exe

```powershell
.\dist\PDFCraft.exe
```

Run on a PC **without** your project folder to confirm it starts. Poppler/Tesseract are **not** bundled — users still install those for convert/OCR features.

---

## 2. Push source code to GitHub

### Create the repository

1. On [github.com](https://github.com) → **New repository**
2. Name it e.g. `pdf-craft`
3. Do **not** add a README if you already have one locally (avoids merge conflicts)

### First push (from your project folder)

```powershell
cd D:\Projects\pdf-craft
git init
git add .
git status
```

Confirm you do **not** see `.venv/`, `dist/`, or `build/` (they are gitignored).

```powershell
git commit -m "Initial release: PDF Craft 1.0.0"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/pdf-craft.git
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username.

### Later updates (source only)

```powershell
git add .
git commit -m "Describe your change"
git push
```

---

## 3. Publish the `.exe` on GitHub Releases

A **Release** is a version tag (e.g. `v1.0.0`) plus optional files users download.

### Option A — GitHub website

1. Open your repo → **Releases** → **Draft a new release**
2. **Choose a tag:** `v1.0.0` → **Create new tag**
3. **Release title:** `PDF Craft 1.0.0`
4. **Description:** short notes (features, needs Poppler for PDF→images, etc.)
5. **Attach files:** drag `dist\PDFCraft.exe` into the assets area
6. **Publish release**

Users go to: `https://github.com/YOUR_USERNAME/pdf-craft/releases` and download `PDFCraft.exe`.

### Option B — GitHub CLI (`gh`)

Install [GitHub CLI](https://cli.github.com/) and login:

```powershell
gh auth login
```

Create the release and upload the exe:

```powershell
cd D:\Projects\pdf-craft
gh release create v1.0.0 dist\PDFCraft.exe `
  --title "PDF Craft 1.0.0" `
  --notes "First stable release. See README for optional Poppler/Tesseract."
```

### Typical release cycle

1. Change code → bump version in `gui/main_window.py` (`APP_VERSION`) and `pyproject.toml`
2. Update `CHANGELOG.md`
3. `git commit` + `git push` (source)
4. `.\build.bat` (local exe)
5. Create new GitHub Release `v1.0.1` with the new `PDFCraft.exe`

Tag name and `APP_VERSION` should match (e.g. both `1.0.0` / `v1.0.0`).

---

## 4. What goes where

| Item | In git repo? | On Release? |
|------|----------------|-------------|
| `.py` source, `assets/`, `docs/` | Yes | — |
| `assets/icon.ico`, `logo.png` | Yes | (also inside exe) |
| `.venv/` | No (gitignore) | No |
| `build/`, `dist/` | No (gitignore) | No |
| `PDFCraft.exe` | **No** | **Yes** (upload) |

---

## 5. Optional: README download link

After publishing, add to README:

```markdown
## Download

[Latest release (Windows)](https://github.com/YOUR_USERNAME/pdf-craft/releases/latest)
```

---

## Troubleshooting builds

| Problem | Fix |
|---------|-----|
| `pyinstaller` not found | `pip install pyinstaller` in `.venv` |
| Build very slow / huge exe | Normal (PyMuPDF, numpy, etc.); first build is slowest |
| Antivirus flags exe | Common for PyInstaller; code-signing helps (advanced) |
| App missing icon | Ensure `assets/icon.ico` exists before `build.bat` |
| `logo.png` not found at runtime | Use path relative to bundle; see PyInstaller `sys._MEIPASS` if loading in code |
