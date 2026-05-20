import customtkinter as ctk
from tkinter import filedialog, messagebox

from core import ocr
from gui.widgets.async_worker import run_async


class OcrTab(ctk.CTkFrame):
    """OCR scanned PDFs to searchable text."""

    def __init__(self, parent, preview_panel=None):
        super().__init__(parent)
        self.configure(fg_color="transparent")
        self._preview = preview_panel
        self._buttons: list[ctk.CTkButton] = []
        self._build()

    def _build(self):
        ctk.CTkLabel(self, text="OCR", font=("Segoe UI", 22, "bold")).pack(pady=10)

        available = ocr.tesseract_available()
        status = "Tesseract: ready" if available else "Tesseract: not found (install + pip install pytesseract)"
        ctk.CTkLabel(self, text=status, text_color=("green" if available else "orange"), wraplength=420).pack(
            padx=16, pady=4
        )

        ctk.CTkLabel(
            self,
            text="Also requires Poppler on PATH. Output PDF keeps visuals and adds a searchable text layer.",
            wraplength=420,
            justify="left",
        ).pack(padx=16, pady=8)

        self.lang_var = ctk.StringVar(value="eng")
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=20, pady=4)
        ctk.CTkLabel(row, text="Language:").pack(side="left")
        ctk.CTkEntry(row, textvariable=self.lang_var, width=120).pack(side="left", padx=8)

        btn = ctk.CTkButton(self, text="OCR PDF → Searchable PDF", command=self._run_ocr)
        btn.pack(pady=12, padx=20, fill="x")
        self._buttons.append(btn)
        if not available:
            btn.configure(state="disabled")

    def _run_ocr(self):
        path = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if not path:
            return
        out = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
        if not out:
            return
        lang = self.lang_var.get().strip() or "eng"

        def work():
            ocr.ocr_pdf(path, out, lang=lang)

        def on_ok():
            messagebox.showinfo("PDF Craft", f"Searchable PDF saved:\n{out}")
            if self._preview:
                self._preview.load_path(out)

        run_async(
            self.winfo_toplevel(),
            work,
            on_success=on_ok,
            on_error=lambda e: messagebox.showerror("PDF Craft", str(e)),
            busy_widgets=self._buttons,
        )
