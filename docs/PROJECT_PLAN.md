# PDF Craft — Project Plan

**PDF Craft** is an open-source desktop PDF editor. This document describes the current codebase, technology stack, gaps, and a phased plan to reach a complete, GitHub-ready release.

---

## 1. Vision

Deliver a **free, offline-first, cross-platform desktop app** that covers everyday PDF workflows without subscriptions or cloud uploads:

| Category | Target capabilities |
|----------|---------------------|
| **Organize** | Merge, split, reorder, extract, delete pages |
| **Transform** | Rotate, crop, compress, PDF ↔ images |
| **Convert** | PDF ↔ Word (best-effort), images → PDF |
| **View & edit** | Page preview, thumbnails, basic annotations (highlight, text, shapes) |
| **Polish** | Dark/light theme, drag-and-drop, undo for destructive ops, clear errors |

The repo today is a **working prototype**: core PDF manipulation exists in the backend; the UI exposes only part of it, and preview/conversion modules are not wired in.

---

## 2. Technology Stack

### 2.1 Runtime & language

| Layer | Choice | Notes |
|-------|--------|-------|
| Language | **Python 3.x** | Matches existing code and PyInstaller packaging |
| UI toolkit | **CustomTkinter 5.2** | Modern themed widgets on top of Tkinter |
| Stdlib UI | **tkinter** | File dialogs, `messagebox`, `ttk` (imported in `main_window` but unused) |

### 2.2 PDF & document libraries

| Library | Version (venv) | Role in PDF Craft |
|---------|----------------|-------------------|
| **pypdf** | 6.9.0 | Merge, split, extract, delete, rotate (`core/pdf_tools.py`) |
| **PyMuPDF (fitz)** | 1.27.2 | Rasterize pages for preview (`gui/preview.py`) |
| **pdf2image** | 1.17.0 | PDF → PNG/JPEG (`core/converters.py`; needs **Poppler** on PATH) |
| **Pillow** | 12.1.1 | Image handling, `ImageTk` for preview, images → PDF |
| **pdf2docx** | 0.5.12 | PDF → Word (`core/converters.py`) |
| **docx2pdf** | 0.1.8 | Word → PDF via **Microsoft Word on Windows** only |
| **python-docx** | 1.2.0 | Transitive dependency of conversion stack |
| **opencv-python-headless** | 4.13 | Transitive (pdf2docx layout/analysis) |

### 2.3 Packaging & distribution

| Tool | Role |
|------|------|
| **PyInstaller 6.19** | Single-file Windows `.exe` (`build.bat`, `PDFEditor.spec`) |
| **assets/** | Referenced for `icon.ico` and bundled data — **not present in repo yet** |

### 2.4 Installed but unused

| Package | Intended use |
|---------|----------------|
| **tkinterdnd2** | Drag-and-drop files into the app (not integrated) |

### 2.5 Platform dependencies (document for users)

| Feature | Windows | macOS | Linux |
|---------|---------|-------|-------|
| Core PDF tools (pypdf) | Yes | Yes | Yes |
| Preview (PyMuPDF) | Yes | Yes | Yes |
| PDF → images (pdf2image) | Yes + Poppler | Yes + Poppler | Yes + Poppler |
| PDF → Word | Yes | Yes | Yes |
| Word → PDF (docx2pdf) | Yes (MS Word) | Limited / different path | No (needs alternative) |

---

## 3. Repository Layout (Current)

```
pdf-craft/
├── main.py                 # Entry: MainWindow → mainloop()
├── core/
│   ├── pdf_tools.py        # Split, merge, extract, delete, rotate
│   └── converters.py       # PDF↔images, PDF↔Word, Word→PDF
├── gui/
│   ├── main_window.py      # CTk shell + tab host
│   ├── pdf_tab.py          # Buttons → pdf_tools (only integrated UI)
│   └── preview.py          # fitz + PIL page render (not used by UI)
├── build.bat               # PyInstaller one-file build (Windows)
├── PDFEditor.spec          # PyInstaller spec (name still "PDFEditor")
├── build/                  # PyInstaller build artifacts (should be gitignored)
├── dist/                   # Output exe (gitignored when added)
├── .venv/                  # Local virtualenv (gitignored)
└── docs/
    └── PROJECT_PLAN.md     # This file
```

**Missing for open source (to add):**

- `requirements.txt` (pin from `pip freeze` subset)
- `README.md`, `LICENSE`, `.gitignore`
- `assets/icon.ico` (referenced by spec/build)
- `core/__init__.py`, `gui/__init__.py` (optional but conventional)
- Tests (`tests/`), CI (GitHub Actions)

---

## 4. Architecture

### 4.1 Layering

```
┌─────────────────────────────────────────────────────────┐
│  gui/          Presentation (CustomTkinter)             │
│  main_window, pdf_tab, [future: preview_tab, convert] │
└──────────────────────────┬──────────────────────────────┘
                           │ calls
┌──────────────────────────▼──────────────────────────────┐
│  core/         Domain logic (no UI imports)             │
│  pdf_tools, converters, [future: annotate, compress]    │
└──────────────────────────┬──────────────────────────────┘
                           │ uses
┌──────────────────────────▼──────────────────────────────┐
│  Libraries     pypdf, PyMuPDF, pdf2image, pdf2docx, …   │
└─────────────────────────────────────────────────────────┘
```

**Principle:** Keep `core/` free of `customtkinter` so logic can be tested and reused (CLI later if desired).

### 4.2 Current data flow (implemented path)

```mermaid
flowchart LR
    User --> PDFToolsTab
    PDFToolsTab --> filedialog
    PDFToolsTab --> pdf_tools
    pdf_tools --> pypdf
    pypdf --> OutputFiles
```

### 4.3 Planned data flow (preview + convert)

```mermaid
flowchart TB
    subgraph gui
        MW[MainWindow]
        Tools[PDFToolsTab]
        Prev[PreviewPanel]
        Conv[ConvertTab]
    end
    subgraph core
        PT[pdf_tools]
        CV[converters]
        PR[preview helpers]
    end
    MW --> Tools & Prev & Conv
    Tools --> PT
    Conv --> CV
    Prev --> PR
    PT --> pypdf
    CV --> pdf2image / pdf2docx / docx2pdf
    PR --> fitz
```

---

## 5. Module Reference (Codebase)

### 5.1 `main.py`

- Instantiates `gui.main_window.MainWindow` and runs `mainloop()`.
- No CLI args, logging, or crash handling yet.

### 5.2 `gui/main_window.py`

- `CTk` window: title **"PDF Editor"** (should become **"PDF Craft"**), `800×600`.
- Single tab **"PDF Tools"** hosting `PDFToolsTab`.
- Imports `ttk` but does not use it.

### 5.3 `gui/pdf_tab.py`

| UI action | Core function | UX notes |
|-----------|---------------|----------|
| Split PDF | `split_pdf` | Output folder picker; one PDF per page |
| Merge PDFs | `merge_pdfs` | Multi-select open files |
| Extract Pages | `extract_pages` | Comma-separated 1-based page numbers via `CTkInputDialog` |
| Delete Pages | `delete_pages` | Same input pattern |
| Rotate Pages | `rotate_pages(..., "right")` | Only clockwise; no left/ per-page choice |

- Uses `messagebox` for success/errors; minimal validation (e.g. empty save path on merge).
- No progress UI for large files.

### 5.4 `core/pdf_tools.py`

| Function | Behavior |
|----------|----------|
| `split_pdf` | Writes `page_1.pdf`, `page_2.pdf`, … under `output_dir` |
| `merge_pdfs` | Appends all pages from each file in order |
| `extract_pages` | 1-based indices; skips out-of-range silently |
| `delete_pages` | 1-based page numbers to remove |
| `rotate_pages` | ±90° on **every** page |

**Not implemented here:** reorder pages, password encrypt/decrypt, metadata, compression, watermarks, annotations.

### 5.5 `core/converters.py`

| Function | Behavior | UI status |
|----------|----------|-----------|
| `pdf_to_images` | Saves `page_N.png` under folder | **Not wired** |
| `images_to_pdf` | Combines image paths into one PDF | **Not wired** |
| `word_to_pdf` | docx2pdf | **Not wired**; Windows + Word |
| `pdf_to_word` | pdf2docx Converter | **Not wired** |

Path separators use `/` in f-strings; prefer `os.path.join` for cross-platform builds.

### 5.6 `gui/preview.py`

- `render_page(pdf_path, page_number=0)` → `ImageTk.PhotoImage`.
- Opens document on every call (no caching); no zoom or multi-page UI.
- **Not imported** anywhere in the app today.

### 5.7 Build (`build.bat`, `PDFEditor.spec`)

- One-file, windowed exe, icon `assets/icon.ico`, bundles `assets` folder.
- Product name in artifacts is still **PDFEditor** — align with **PDFCraft** for release.
- `build.bat` deletes `*.spec` then runs PyInstaller (regenerates spec); keep one canonical spec in repo for reproducible CI.

---

## 6. Feature Matrix: Done vs Planned

| Feature | Backend | UI | Priority |
|---------|---------|-----|----------|
| Split / merge / extract / delete / rotate | Done | Done | Maintain |
| Rotate left / per-page / angle | Partial | No | P1 |
| Page reorder (drag thumbnails) | No | No | P1 |
| In-app PDF preview + navigation | Partial (`preview.py`) | No | P1 |
| PDF ↔ images | Done | No | P1 |
| PDF ↔ Word | Done | No | P2 (document limits) |
| Compress PDF | No | No | P2 |
| Crop pages | No | No | P2 |
| Encrypt / decrypt password | No | No | P2 |
| Annotations (highlight, note, draw) | No | No | P3 |
| OCR (optional Tesseract) | No | No | P3 |
| Recent files / batch queue | No | No | P2 |
| Settings (theme, default paths) | No | No | P2 |
| Undo / non-destructive workflow | No | No | P3 |

---

## 7. Phased Roadmap

### Phase 0 — Open-source foundation (1–2 days)

**Goal:** Repo is cloneable and trustworthy on GitHub.

- [ ] Add `README.md`: screenshots, features, install, Poppler/Word notes
- [ ] Choose and add `LICENSE` (MIT or Apache-2.0 recommended)
- [ ] Add `.gitignore`: `.venv/`, `build/`, `dist/`, `__pycache__/`, `*.spec` if regenerated locally
- [ ] Add `requirements.txt` from pinned direct dependencies
- [ ] Rename branding: window title, exe name **PDFCraft**, repo **pdf-craft**
- [ ] Add `assets/icon.ico` (or remove icon refs until asset exists)
- [ ] English UI strings and docstrings (code has mixed Persian comments today)
- [ ] Fix `build.bat` to not delete tracked spec; document build steps in README

### Phase 1 — Complete “toolkit” product (1–2 weeks)

**Goal:** Everything in `core/` is usable from the GUI with clear errors.

- [ ] **Convert tab**: PDF→images, images→PDF, PDF→Word, Word→PDF with platform guards
- [ ] **Preview panel**: thumbnail strip + main canvas; page prev/next; use `render_page` with doc cache
- [ ] Wire **tkinterdnd2** on main window for drop-to-open
- [ ] Input validation: cancel dialogs, invalid page lists, empty merge output
- [ ] Background thread + progress bar for long operations (convert, large merge)
- [ ] `core` helpers: `reorder_pages`, `rotate_pages` with page list + direction
- [ ] Optional: “Save as” overwrite confirmation

### Phase 2 — Editor experience (2–4 weeks) ✅ v0.2.0

**Goal:** Feels like an editor, not only a batch tool.

- [x] Thumbnail sidebar with drag-and-drop reorder → `merge` order or rewrite PDF
- [x] Rotate/crop/delete selected pages from preview selection
- [x] Basic annotations via PyMuPDF (highlight, free text, rectangle)
- [x] Export annotated PDF
- [x] Compress preset (PyMuPDF save with garbage/deflate) 
- [x] Settings: appearance mode, last directory, default zoom

### Phase 3 — Quality & reach ✅ (v0.3.0)

- [x] Unit tests for `pdf_tools` (temp files, page counts)
- [x] GitHub Actions: lint (`ruff`), test
- [x] macOS / Linux build notes (`docs/BUILD.md`)
- [x] Word → PDF scoped to Windows; documented in `docs/PLATFORMS.md`
- [x] Issue templates, CONTRIBUTING.md, CODE_OF_CONDUCT
- [x] Versioning and changelog
- [x] Resizable tools/editor split; fit page; focus & fullscreen viewing
- [ ] Optional Windows build artifact in CI (manual `build.bat` documented)

### Phase 4 — Nice-to-have ✅ v1.0.0

- [x] OCR tab (Tesseract + pdf2image + pytesseract)
- [x] CLI subcommands mirroring `core` for scripting
- [x] Plugin hook for custom tools (`~/.pdf-craft/plugins/`)
- [ ] i18n (gettext) — deferred until requested
- [x] Encrypt / decrypt PDF (pypdf)

---

## 8. Recommended Target Structure

```
pdf-craft/
├── main.py
├── requirements.txt
├── pyproject.toml              # optional: ruff, pytest config
├── PDFCraft.spec
├── assets/
│   └── icon.ico
├── core/
│   ├── __init__.py
│   ├── pdf_tools.py
│   ├── converters.py
│   ├── preview.py            # move fitz logic out of gui
│   └── annotations.py        # Phase 2
├── gui/
│   ├── __init__.py
│   ├── main_window.py
│   ├── pdf_tab.py
│   ├── convert_tab.py
│   ├── preview_panel.py
│   └── widgets/              # shared progress, file list
├── tests/
│   └── test_pdf_tools.py
└── docs/
    ├── PROJECT_PLAN.md
    ├── ARCHITECTURE.md       # optional split later
    └── BUILD.md              # Poppler, PyInstaller, codesign
```

---

## 9. Technical Decisions (for consistency)

| Topic | Recommendation |
|-------|----------------|
| PDF manipulation default | **pypdf** for structure-only ops; **PyMuPDF** for render, compress, annotate |
| Long tasks | `threading` + queue to UI thread; disable buttons while running |
| Page indexing | **1-based** in UI; convert at `core` boundary if libraries need 0-based |
| Paths | Always `os.path.join`; never hardcode `\` or `/` |
| Errors | Raise typed exceptions in `core`; catch in GUI → `messagebox` + log |
| Word conversion | Document as best-effort; complex PDFs will not convert perfectly |

---

## 10. Open-Source Release Checklist

### Repository

- [ ] Public GitHub repo `pdf-craft` with topics: `pdf`, `python`, `desktop`, `customtkinter`
- [x] `.gitignore` excludes `.venv`, `build/`, `dist/`

### Legal & community

- [x] LICENSE (MIT)
- [x] `NOTICE` for third-party libraries
- [x] CONTRIBUTING.md, CODE_OF_CONDUCT, issue templates

### Quality bar for v1.0.0

- [x] Core features reachable from GUI or CLI
- [x] Unit tests (pdf tools, document, CLI, encrypt, plugins)
- [x] Platform/limitation docs (`PLATFORMS.md`, `BUILD.md`)

### Release artifacts

- [ ] GitHub Release with `PDFCraft.exe` from `build.bat`
- [x] Build documented in `docs/BUILD.md`

---

## 11. Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| `docx2pdf` only works with MS Word on Windows | Separate “Convert” docs; hide or disable on other OS |
| `pdf2image` requires Poppler | README + detect PATH; link to Poppler downloads |
| Large PDFs freeze UI | Background workers + cancel |
| PyInstaller bundle size (numpy/opencv) | Exclude unused modules in spec; lazy-import heavy converters |
| pdf2docx quality on scanned PDFs | Set expectations; future OCR phase |
| Missing `assets/` breaks build | Add placeholder icon or make icon optional in spec |

---

## 12. Success Criteria

**Minimum viable open-source release (v0.1.0):**

- Branded **PDF Craft** app
- PDF Tools tab fully stable
- Convert tab wired with clear platform requirements
- Basic preview with page navigation
- README + LICENSE + requirements + reproducible build docs

**Complete PDF editor (v1.0):**

- Preview-driven page management (reorder, rotate, delete selection)
- Basic annotations and export
- Compress and optional encryption
- Automated tests and CI green on main

---

## 13. Immediate Next Steps (suggested order)

1. Add `requirements.txt`, `.gitignore`, `README.md`, `LICENSE`, and `assets/icon.ico`.
2. Rebrand UI and PyInstaller output to **PDF Craft** / `PDFCraft.exe`.
3. Add **Convert** tab calling `core.converters` with error handling and Poppler/Word checks.
4. Integrate **preview** into main window (split layout: tools + viewer).
5. Harden `pdf_tab` validation and run operations off the UI thread.
6. Add `tests/test_pdf_tools.py` and GitHub Actions workflow.

This plan should be updated as phases complete; track checkboxes in PRs or convert Phase items into GitHub Issues/milestones.
