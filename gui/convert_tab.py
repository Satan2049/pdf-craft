import os
import sys

import customtkinter as ctk
from tkinter import filedialog

from core import converters
from gui.widgets.tool_helpers import (
    initial_open_dir,
    pick_output_dir,
    remember_open_dir,
    remember_output_path,
    resolve_input_pdf,
    run_tool_task,
)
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


class ConvertTab(ctk.CTkFrame):
    """PDF ↔ images and PDF ↔ Word conversions."""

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
            text="Convert",
            font=("Segoe UI", 22, "bold"),
            text_color=TEXT_TITLE,
        ).pack(anchor="w", padx=12, pady=(8, 4))
        themed_label(
            scroll,
            text="PDF → images needs Poppler on PATH. Word → PDF needs Windows and Microsoft Word.",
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

        actions = [
            ("PDF to Images", "Export pages as PNG files", self.pdf_to_images),
            ("Images to PDF", "Combine image files", self.images_to_pdf),
            ("PDF to Word", "Export as DOCX", self.pdf_to_word),
        ]
        if sys.platform == "win32":
            actions.append(("Word to PDF", "Requires Microsoft Word", self.word_to_pdf))

        themed_label(
            scroll,
            text="Formats",
            font=("Segoe UI", 14, "bold"),
            text_color=TEXT_SECTION,
        ).pack(anchor="w", padx=GROUP_PADX, pady=SECTION_PADY)

        for title, subtitle, cmd in actions:
            frame = panel_frame(scroll)
            frame.pack(fill="x", padx=GROUP_PADX, pady=ITEM_PADY)
            btn = ctk.CTkButton(frame, text=title, command=cmd)
            btn.pack(fill="x")
            themed_label(frame, text=subtitle, text_color=TEXT_MUTED, font=("Segoe UI", 10)).pack(
                anchor="w", padx=4, pady=(2, 0)
            )
            self._buttons.append(btn)

    def _pick_file(self) -> None:
        resolve_input_pdf(self._preview, self._settings, allow_pick=True)
        self._file_panel.refresh()

    def _run(self, work, success_msg: str, *, progress_label: str):
        run_tool_task(
            self._main or self.winfo_toplevel(),
            work=work,
            busy_widgets=self._buttons,
            progress_label=progress_label,
            success_message=success_msg,
        )

    def pdf_to_images(self):
        pdf = resolve_input_pdf(self._preview, self._settings)
        if not pdf:
            return
        out = pick_output_dir(self._settings, pdf, title="Output folder for images")
        if not out:
            return

        def work():
            converters.pdf_to_images(pdf, out)

        self._run(work, f"Images saved to {out}", progress_label="Converting to images…")

    def images_to_pdf(self):
        images = filedialog.askopenfilenames(
            title="Select images",
            initialdir=initial_open_dir(self._settings),
            filetypes=[
                ("Images", "*.png;*.jpg;*.jpeg;*.bmp;*.gif;*.tiff"),
                ("All", "*.*"),
            ],
        )
        if not images:
            return
        out = filedialog.asksaveasfilename(
            title="Save PDF",
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf")],
        )
        if not out:
            return
        remember_output_path(self._settings, out)
        paths = sorted(images, key=lambda p: os.path.basename(p).lower())

        def work():
            converters.images_to_pdf(paths, out)

        self._run(work, f"PDF saved: {os.path.basename(out)}", progress_label="Building PDF from images…")

    def pdf_to_word(self):
        pdf = resolve_input_pdf(self._preview, self._settings)
        if not pdf:
            return
        out = filedialog.asksaveasfilename(
            title="Save Word document",
            initialdir=os.path.dirname(pdf),
            initialfile=os.path.splitext(os.path.basename(pdf))[0] + ".docx",
            defaultextension=".docx",
            filetypes=[("Word", "*.docx")],
        )
        if not out:
            return
        remember_output_path(self._settings, out)

        def work():
            converters.pdf_to_word(pdf, out)

        self._run(work, f"Document saved: {os.path.basename(out)}", progress_label="Converting to Word…")

    def word_to_pdf(self):
        docx = filedialog.askopenfilename(
            title="Select Word document",
            initialdir=initial_open_dir(self._settings),
            filetypes=[("Word", "*.docx")],
        )
        if not docx:
            return
        remember_open_dir(self._settings, docx)
        out = filedialog.asksaveasfilename(
            title="Save PDF",
            initialdir=os.path.dirname(docx),
            initialfile=os.path.splitext(os.path.basename(docx))[0] + ".pdf",
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf")],
        )
        if not out:
            return
        remember_output_path(self._settings, out)

        def work():
            converters.word_to_pdf(docx, out)

        self._run(work, f"PDF saved: {os.path.basename(out)}", progress_label="Converting to PDF…")
