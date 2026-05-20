import customtkinter as ctk
from tkinter import filedialog, messagebox

from core import pdf_tools
from gui.widgets.async_worker import run_async


def _parse_pages(text: str) -> list[int]:
    parts = [p.strip() for p in text.split(",") if p.strip()]
    if not parts:
        raise ValueError("Enter at least one page number.")
    return [int(p) for p in parts]


class PDFToolsTab(ctk.CTkFrame):
    """Merge, split, extract, delete, and rotate PDF pages."""

    def __init__(self, parent, preview_panel=None):
        super().__init__(parent)
        self.configure(fg_color="transparent")
        self._preview = preview_panel
        self._buttons: list[ctk.CTkButton] = []
        self._build()

    def _build(self):
        ctk.CTkLabel(self, text="PDF Tools", font=("Segoe UI", 22, "bold")).pack(pady=10)

        actions = [
            ("Split PDF (one file per page)", self.split_pdf),
            ("Merge PDFs", self.merge_pdfs),
            ("Extract Pages", self.extract_pages),
            ("Delete Pages", self.delete_pages),
            ("Rotate All Pages Right", lambda: self.rotate("right")),
            ("Rotate All Pages Left", lambda: self.rotate("left")),
            ("Encrypt PDF (password)", self.encrypt_pdf),
            ("Decrypt PDF (password)", self.decrypt_pdf),
        ]
        for label, cmd in actions:
            btn = ctk.CTkButton(self, text=label, command=cmd)
            btn.pack(pady=5, padx=20, fill="x")
            self._buttons.append(btn)

    def _open_in_preview(self, path: str | None):
        if path and self._preview:
            self._preview.load_path(path)

    def _run(self, work, success_msg: str, preview_path: str | None = None):
        def on_ok():
            messagebox.showinfo("PDF Craft", success_msg)
            if preview_path:
                self._open_in_preview(preview_path)

        run_async(
            self.winfo_toplevel(),
            work,
            on_success=on_ok,
            on_error=lambda e: messagebox.showerror("PDF Craft", str(e)),
            busy_widgets=self._buttons,
        )

    def split_pdf(self):
        path = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if not path:
            return
        self._open_in_preview(path)
        output_dir = filedialog.askdirectory(title="Output folder")
        if not output_dir:
            return

        def work():
            pdf_tools.split_pdf(path, output_dir)

        self._run(work, f"Pages saved to:\n{output_dir}")

    def merge_pdfs(self):
        files = filedialog.askopenfilenames(filetypes=[("PDF", "*.pdf")])
        if not files:
            return
        output = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
        if not output:
            return

        def work():
            pdf_tools.merge_pdfs(files, output)

        self._run(work, "PDFs merged successfully.", preview_path=output)

    def extract_pages(self):
        path = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if not path:
            return
        self._open_in_preview(path)

        pages_str = ctk.CTkInputDialog(
            title="Extract Pages",
            text="Page numbers (comma-separated, 1-based):",
        ).get_input()
        if not pages_str:
            return
        try:
            pages = _parse_pages(pages_str)
        except ValueError as exc:
            messagebox.showerror("PDF Craft", str(exc))
            return

        output = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
        if not output:
            return

        def work():
            pdf_tools.extract_pages(path, output, pages)

        self._run(work, "Pages extracted.", preview_path=output)

    def delete_pages(self):
        path = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if not path:
            return
        self._open_in_preview(path)

        pages_str = ctk.CTkInputDialog(
            title="Delete Pages",
            text="Pages to delete (comma-separated, 1-based):",
        ).get_input()
        if not pages_str:
            return
        try:
            pages = _parse_pages(pages_str)
        except ValueError as exc:
            messagebox.showerror("PDF Craft", str(exc))
            return

        output = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
        if not output:
            return

        def work():
            pdf_tools.delete_pages(path, output, pages)

        self._run(work, "Pages deleted.", preview_path=output)

    def rotate(self, direction: str):
        path = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if not path:
            return
        self._open_in_preview(path)
        output = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
        if not output:
            return

        def work():
            pdf_tools.rotate_pages(path, output, direction=direction)

        label = "clockwise" if direction == "right" else "counter-clockwise"
        self._run(work, f"All pages rotated {label}.", preview_path=output)

    def encrypt_pdf(self):
        path = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if not path:
            return
        output = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
        if not output:
            return
        password = ctk.CTkInputDialog(text="Enter password:", title="Encrypt PDF").get_input()
        if not password:
            return

        def work():
            pdf_tools.encrypt_pdf(path, output, password)

        self._run(work, "PDF encrypted.", preview_path=output)

    def decrypt_pdf(self):
        path = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if not path:
            return
        output = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
        if not output:
            return
        password = ctk.CTkInputDialog(text="Enter password:", title="Decrypt PDF").get_input()
        if not password:
            return

        def work():
            pdf_tools.decrypt_pdf(path, output, password)

        self._run(work, "PDF decrypted.", preview_path=output)
