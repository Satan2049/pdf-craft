import os
import sys

import customtkinter as ctk
from tkinter import filedialog, messagebox

from core import converters
from gui.widgets.async_worker import run_async


class ConvertTab(ctk.CTkFrame):
    """PDF ↔ images and PDF ↔ Word conversions."""

    def __init__(self, parent, preview_panel=None):
        super().__init__(parent)
        self.configure(fg_color="transparent")
        self._preview = preview_panel
        self._buttons: list[ctk.CTkButton] = []
        self._build()

    def _build(self):
        ctk.CTkLabel(self, text="Convert", font=("Segoe UI", 22, "bold")).pack(pady=10)

        note = (
            "PDF → images needs Poppler on your PATH. "
            "Word → PDF needs Windows and Microsoft Word."
        )
        ctk.CTkLabel(self, text=note, wraplength=420, justify="left").pack(padx=16, pady=(0, 12))

        actions = [
            ("PDF to Images (PNG)", self.pdf_to_images),
            ("Images to PDF", self.images_to_pdf),
            ("PDF to Word (DOCX)", self.pdf_to_word),
        ]
        if sys.platform == "win32":
            actions.append(("Word to PDF", self.word_to_pdf))

        for label, cmd in actions:
            btn = ctk.CTkButton(self, text=label, command=cmd)
            btn.pack(pady=5, padx=20, fill="x")
            self._buttons.append(btn)

    def _run(self, work, success_msg: str):
        run_async(
            self.winfo_toplevel(),
            work,
            on_success=lambda: messagebox.showinfo("PDF Craft", success_msg),
            on_error=lambda e: messagebox.showerror("PDF Craft", str(e)),
            busy_widgets=self._buttons,
        )

    def pdf_to_images(self):
        pdf = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if not pdf:
            return
        out = filedialog.askdirectory(title="Output folder for images")
        if not out:
            return

        def work():
            converters.pdf_to_images(pdf, out)

        self._run(work, f"Images saved to:\n{out}")

    def images_to_pdf(self):
        images = filedialog.askopenfilenames(
            title="Select images",
            filetypes=[
                ("Images", "*.png;*.jpg;*.jpeg;*.bmp;*.gif;*.tiff"),
                ("All", "*.*"),
            ],
        )
        if not images:
            return
        out = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
        if not out:
            return

        paths = sorted(images, key=lambda p: os.path.basename(p).lower())

        def work():
            converters.images_to_pdf(paths, out)

        self._run(work, f"PDF saved:\n{out}")

    def pdf_to_word(self):
        pdf = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if not pdf:
            return
        out = filedialog.asksaveasfilename(defaultextension=".docx", filetypes=[("Word", "*.docx")])
        if not out:
            return

        def work():
            converters.pdf_to_word(pdf, out)

        self._run(work, f"Document saved:\n{out}")

    def word_to_pdf(self):
        docx = filedialog.askopenfilename(filetypes=[("Word", "*.docx")])
        if not docx:
            return
        out = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
        if not out:
            return

        def work():
            converters.word_to_pdf(docx, out)

        self._run(work, f"PDF saved:\n{out}")
