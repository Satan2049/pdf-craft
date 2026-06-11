# Changelog

All notable changes to PDF Craft are documented here.

## [1.2.0] - 2026-06-11

### Added

- **Close PDF** — header button and `Ctrl+W`, with save prompt for unsaved changes
- **Status bar** — progress indicator, persistent messages, and fading toasts for quick actions
- **Working file banner** — PDF Tools, Convert, and OCR tabs default to the open document
- **Recent files** — empty-state list when no PDF is loaded
- **Keyboard shortcuts** — `Ctrl+O` / `Ctrl+S` / `Ctrl+W`, `←` / `→` pages, `Delete` page, `Ctrl+scroll` zoom
- **Inline tool inputs** — page numbers and passwords in the tools panel (fewer dialog chains)
- **View menu** — Focus mode and fullscreen moved out of the main editor toolbar
- Theme helpers (`gui/widgets/theme.py`) for consistent light/dark styling

### Changed

- **UX overhaul** — grouped tools panel, combined page/zoom bar, clearer empty state, batch vs editor guidance
- **Smarter defaults** — fit page on open, narrower tools panel, remembered output folder
- **Visual polish** — active tool highlighting, softer splitter sash, section spacing, toast fade-out
- **App icon** — window/taskbar icon from `assets/logo.png` via `scripts/make_icon.py`
- Appearance settings use `System` / `Light` / `Dark` (normalized on load and save)

### Fixed

- Light mode text unreadable (black labels on dark panels) and editor header contrast
- Stuck resize cursor after dragging the tools/editor splitter
- Invalid `icon.ico` when PNG was renamed without conversion

## [1.0.0] - 2026-05-19

### Added

- **OCR tab** — scanned PDF → searchable PDF (Tesseract + Poppler + pytesseract)
- **CLI** — `python main.py cli <command>` for split, merge, extract, rotate, compress, encrypt, OCR, convert ([docs/CLI.md](docs/CLI.md))
- **Plugins** — load tools from `~/.pdf-craft/plugins/` ([docs/PLUGINS.md](docs/PLUGINS.md))
- **Encrypt / decrypt** PDF with password (GUI + CLI)
- `NOTICE` for third-party licenses
- `pdfcraft` console script entry point

### Changed

- PDF Craft **v1.0.0** — feature-complete for open-source release
- Phase 4 complete; i18n deferred until requested

## [0.3.0] - 2026-05-19

### Added

- **Resizable layout** — drag the vertical sash between Tools (left) and Editor (right); width saved in settings
- **Fit page** — scale the current page to the view (`Fit` button or default in settings)
- **Focus mode** — hide tools column and thumbnails for full-page reading (`Focus` / Esc)
- **Fullscreen** — F11 toggles fullscreen window (Esc exits)
- `gui/layout.py`, `docs/PLATFORMS.md`

### Changed

- Phase 3 documentation and platform limitations clarified
- Settings: tools panel width, fit-page-by-default

## [0.2.1] - 2026-05-19

### Fixed

- Drag-and-drop on Windows with CustomTkinter: load `tkdnd` via `_require()` and register plain `tk.Frame` targets (`gui/dnd.py`) instead of mixing `CTk` with `TkinterDnD.Tk`

### Added (Phase 3)

- `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, issue/PR templates
- `docs/BUILD.md`, `pyproject.toml` with Ruff config
- CI runs `ruff check` before tests

## [0.2.0] - 2026-05-19

### Added

- **Editor panel** with thumbnail sidebar (↑↓ and drag-to-reorder pages)
- Page tools: rotate left/right, delete page, crop (draw on canvas)
- Annotations: highlight, rectangle, free text (draw then enter text)
- Save in-place / Save As with modified indicator
- Compress export (medium preset via PyMuPDF)
- **Settings** dialog: appearance (system/light/dark), default zoom
- Settings persisted to `~/.pdf-craft/settings.json`
- `core/document.py`, `core/annotations.py`, `core/compress.py`, `core/settings.py`
- Unit tests for document, compress, and settings

### Changed

- Preview upgraded to full editor layout with Tk canvas for drawing
- App version 0.2.0; default window size 1280×720

## [0.1.0] - 2026-05-19

### Added

- PDF Craft branding and v0.1.0 window title
- PDF Tools tab with background processing for long operations
- Convert tab: PDF→images, images→PDF, PDF→Word, Word→PDF (Windows)
- Preview panel with page navigation and zoom
- Drag-and-drop PDF open (tkinterdnd2)
- Rotate left and rotate right
- Core `reorder_pages` API
- Unit tests, GitHub Actions CI, MIT license, README
- PyInstaller spec (`PDFCraft.exe`) and `build.bat`

### Changed

- Moved preview rendering to `core/preview.py`
- English UI strings and docstrings throughout
