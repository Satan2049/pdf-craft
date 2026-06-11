import customtkinter as ctk

from core import ocr
from gui.widgets.tool_helpers import pick_output_pdf, resolve_input_pdf, run_tool_task
from gui.widgets.theme import (
    PANEL_TK_BG,
    TEXT_MUTED,
    TEXT_SECTION,
    TEXT_TITLE,
    panel_frame,
    scrollable_frame,
    themed_label,
)
from gui.widgets.ui_constants import GROUP_PADX, ITEM_PADY, SECTION_PADY
from gui.widgets.working_file_panel import WorkingFilePanel


class OcrTab(ctk.CTkFrame):
    """OCR scanned PDFs to searchable text."""

    def __init__(self, parent, preview_panel=None, settings=None, main_window=None):
        super().__init__(parent, fg_color=PANEL_TK_BG)
        self._preview = preview_panel
        self._settings = settings
        self._main = main_window
        self._buttons: list[ctk.CTkButton] = []
        self._build()

    def refresh_working_file(self) -> None:
        if hasattr(self, "_file_panel"):
            self._file_panel.refresh()

    def _build(self):
        scroll = scrollable_frame(self)
        scroll.pack(fill="both", expand=True)

        themed_label(
            scroll,
            text="OCR",
            font=("Segoe UI", 22, "bold"),
            text_color=TEXT_TITLE,
        ).pack(anchor="w", padx=12, pady=(8, 4))

        available = ocr.tesseract_available()
        status = "Tesseract: ready" if available else "Tesseract: not found (install + pip install pytesseract)"
        themed_label(
            scroll,
            text=status,
            text_color=("green", "lightgreen") if available else ("orange", "orange"),
            wraplength=360,
        ).pack(anchor="w", padx=12, pady=4)

        themed_label(
            scroll,
            text="Requires Poppler on PATH. Output keeps visuals and adds a searchable text layer.",
            wraplength=360,
            justify="left",
            text_color=TEXT_MUTED,
            font=("Segoe UI", 11),
        ).pack(anchor="w", padx=12, pady=(0, 8))

        self._file_panel = WorkingFilePanel(
            scroll,
            self._preview,
            self._settings,
            on_pick_file=self._pick_file,
        )
        self._file_panel.pack(fill="x", padx=12, pady=(0, 12))

        themed_label(
            scroll,
            text="Run",
            font=("Segoe UI", 14, "bold"),
            text_color=TEXT_SECTION,
        ).pack(anchor="w", padx=GROUP_PADX, pady=SECTION_PADY)

        self.lang_var = ctk.StringVar(value="eng")
        row = panel_frame(scroll)
        row.pack(fill="x", padx=GROUP_PADX, pady=ITEM_PADY)
        themed_label(row, text="Language code:", text_color=TEXT_MUTED).pack(side="left")
        ctk.CTkEntry(row, textvariable=self.lang_var, width=120).pack(side="left", padx=8)

        btn = ctk.CTkButton(scroll, text="OCR → Searchable PDF", command=self._run_ocr)
        btn.pack(pady=(ITEM_PADY, 12), padx=GROUP_PADX, fill="x")
        self._buttons.append(btn)
        if not available:
            btn.configure(state="disabled")

    def _pick_file(self) -> None:
        resolve_input_pdf(self._preview, self._settings, allow_pick=True)
        self._file_panel.refresh()

    def _run_ocr(self):
        path = resolve_input_pdf(self._preview, self._settings)
        if not path:
            return
        out = pick_output_pdf(self._settings, path, title="Save searchable PDF", suffix="_ocr")
        if not out:
            return
        lang = self.lang_var.get().strip() or "eng"

        def work():
            ocr.ocr_pdf(path, out, lang=lang)

        run_tool_task(
            self._main or self.winfo_toplevel(),
            work=work,
            busy_widgets=self._buttons,
            progress_label="Running OCR…",
            success_message=f"Searchable PDF saved: {out}",
            preview_path=out,
            preview=self._preview,
        )
