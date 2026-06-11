import customtkinter as ctk
from tkinter import filedialog, messagebox

from core import pdf_tools
from gui.widgets.tool_helpers import (
    pick_output_dir,
    pick_output_pdf,
    resolve_input_pdf,
    run_tool_task,
)
from gui.widgets.theme import (
    PANEL_TK_BG,
    SEPARATOR,
    TEXT_MUTED,
    TEXT_SECTION,
    TEXT_TITLE,
    panel_frame,
    scrollable_frame,
    themed_label,
)
from gui.widgets.ui_constants import GROUP_PADX, ITEM_PADY, SECTION_PADY
from gui.widgets.working_file_panel import WorkingFilePanel


def _parse_pages(text: str) -> list[int]:
    parts = [p.strip() for p in text.split(",") if p.strip()]
    if not parts:
        raise ValueError("Enter at least one page number.")
    return [int(p) for p in parts]


class PDFToolsTab(ctk.CTkFrame):
    """Merge, split, extract, delete, and rotate PDF pages."""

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
            text="PDF Tools",
            font=("Segoe UI", 22, "bold"),
            text_color=TEXT_TITLE,
        ).pack(anchor="w", padx=12, pady=(8, 4))
        themed_label(
            scroll,
            text="Batch operations create a new file. Use the editor for quick page edits.",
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

        self._section(scroll, "Organize", first=True)
        self._action_button(scroll, "Merge", "Combine multiple PDFs", self.merge_pdfs)
        self._action_button(scroll, "Split", "One file per page", self.split_pdf)

        self._section(scroll, "Pages")
        self._inline_pages(scroll, "Extract", "_extract_pages_var", self.extract_pages)
        self._inline_pages(scroll, "Delete", "_delete_pages_var", self.delete_pages)
        row = panel_frame(scroll)
        row.pack(fill="x", padx=GROUP_PADX, pady=ITEM_PADY)
        btn_r = ctk.CTkButton(row, text="Rotate all right", command=lambda: self.rotate("right"))
        btn_r.pack(side="left", fill="x", expand=True, padx=(0, 4))
        btn_l = ctk.CTkButton(row, text="Rotate all left", command=lambda: self.rotate("left"))
        btn_l.pack(side="left", fill="x", expand=True, padx=(4, 0))
        self._buttons.extend([btn_r, btn_l])

        self._section(scroll, "Security")
        self._inline_password(scroll, "Encrypt", "_encrypt_pw_var", self.encrypt_pdf)
        self._inline_password(scroll, "Decrypt", "_decrypt_pw_var", self.decrypt_pdf)

    def _section(self, parent, title: str, *, first: bool = False) -> None:
        if not first:
            ctk.CTkFrame(parent, height=1, fg_color=SEPARATOR).pack(
                fill="x", padx=GROUP_PADX, pady=(SECTION_PADY[0], 8)
            )
        themed_label(
            parent,
            text=title,
            font=("Segoe UI", 14, "bold"),
            text_color=TEXT_SECTION,
        ).pack(anchor="w", padx=GROUP_PADX, pady=SECTION_PADY if first else (0, SECTION_PADY[1]))

    def _action_button(self, parent, title: str, subtitle: str, command) -> None:
        frame = panel_frame(parent)
        frame.pack(fill="x", padx=GROUP_PADX, pady=ITEM_PADY)
        btn = ctk.CTkButton(frame, text=title, command=command, anchor="w")
        btn.pack(fill="x")
        themed_label(frame, text=subtitle, text_color=TEXT_MUTED, font=("Segoe UI", 10)).pack(
            anchor="w", padx=4, pady=(2, 0)
        )
        self._buttons.append(btn)

    def _inline_pages(self, parent, label: str, attr: str, command) -> None:
        frame = panel_frame(parent)
        frame.pack(fill="x", padx=GROUP_PADX, pady=ITEM_PADY)
        themed_label(
            frame,
            text=f"{label} pages (1-based, comma-separated):",
            text_color=TEXT_MUTED,
        ).pack(anchor="w")
        row = panel_frame(frame)
        row.pack(fill="x", pady=4)
        var = ctk.StringVar(value="1")
        setattr(self, attr, var)
        entry = ctk.CTkEntry(row, textvariable=var, placeholder_text="e.g. 1, 3, 5")
        entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        btn = ctk.CTkButton(row, text=label, width=80, command=command)
        btn.pack(side="right")
        self._buttons.append(btn)

    def _inline_password(self, parent, label: str, attr: str, command) -> None:
        frame = panel_frame(parent)
        frame.pack(fill="x", padx=GROUP_PADX, pady=ITEM_PADY)
        themed_label(frame, text=f"{label} password:", text_color=TEXT_MUTED).pack(anchor="w")
        row = panel_frame(frame)
        row.pack(fill="x", pady=4)
        var = ctk.StringVar()
        setattr(self, attr, var)
        entry = ctk.CTkEntry(row, textvariable=var, show="•", placeholder_text="Password")
        entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        btn = ctk.CTkButton(row, text=label, width=80, command=command)
        btn.pack(side="right")
        self._buttons.append(btn)

    def _pick_file(self) -> None:
        path = resolve_input_pdf(self._preview, self._settings, allow_pick=True)
        if path:
            self._file_panel.refresh()

    def _run(self, work, success_msg: str, *, progress_label: str, preview_path: str | None = None):
        run_tool_task(
            self._main or self.winfo_toplevel(),
            work=work,
            busy_widgets=self._buttons,
            progress_label=progress_label,
            success_message=success_msg,
            preview_path=preview_path,
            preview=self._preview,
        )

    def split_pdf(self):
        path = resolve_input_pdf(self._preview, self._settings)
        if not path:
            return
        output_dir = pick_output_dir(self._settings, path, title="Output folder for split pages")
        if not output_dir:
            return

        def work():
            pdf_tools.split_pdf(path, output_dir)

        self._run(work, f"Pages saved to {output_dir}", progress_label="Splitting PDF…")

    def merge_pdfs(self):
        files = filedialog.askopenfilenames(
            title="Select PDFs to merge",
            filetypes=[("PDF", "*.pdf")],
        )
        if not files:
            return
        output = filedialog.asksaveasfilename(
            title="Save merged PDF",
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf")],
        )
        if not output:
            return

        def work():
            pdf_tools.merge_pdfs(files, output)

        self._run(
            work,
            "PDFs merged successfully.",
            progress_label="Merging PDFs…",
            preview_path=output,
        )

    def extract_pages(self):
        path = resolve_input_pdf(self._preview, self._settings)
        if not path:
            return
        try:
            pages = _parse_pages(self._extract_pages_var.get())
        except ValueError as exc:
            messagebox.showerror("PDF Craft", str(exc))
            return

        output = pick_output_pdf(self._settings, path, title="Save extracted pages", suffix="_extracted")
        if not output:
            return

        def work():
            pdf_tools.extract_pages(path, output, pages)

        self._run(
            work,
            f"Extracted {len(pages)} page(s).",
            progress_label="Extracting pages…",
            preview_path=output,
        )

    def delete_pages(self):
        path = resolve_input_pdf(self._preview, self._settings)
        if not path:
            return
        try:
            pages = _parse_pages(self._delete_pages_var.get())
        except ValueError as exc:
            messagebox.showerror("PDF Craft", str(exc))
            return

        output = pick_output_pdf(self._settings, path, title="Save PDF without deleted pages", suffix="_trimmed")
        if not output:
            return

        def work():
            pdf_tools.delete_pages(path, output, pages)

        self._run(
            work,
            f"Removed {len(pages)} page(s).",
            progress_label="Deleting pages…",
            preview_path=output,
        )

    def rotate(self, direction: str):
        path = resolve_input_pdf(self._preview, self._settings)
        if not path:
            return
        suffix = "_rotated_r" if direction == "right" else "_rotated_l"
        output = pick_output_pdf(self._settings, path, title="Save rotated PDF", suffix=suffix)
        if not output:
            return

        def work():
            pdf_tools.rotate_pages(path, output, direction=direction)

        label = "clockwise" if direction == "right" else "counter-clockwise"
        self._run(
            work,
            f"All pages rotated {label}.",
            progress_label="Rotating pages…",
            preview_path=output,
        )

    def encrypt_pdf(self):
        path = resolve_input_pdf(self._preview, self._settings)
        if not path:
            return
        password = self._encrypt_pw_var.get().strip()
        if not password:
            messagebox.showwarning("PDF Craft", "Enter a password.")
            return
        output = pick_output_pdf(self._settings, path, title="Save encrypted PDF", suffix="_encrypted")
        if not output:
            return

        def work():
            pdf_tools.encrypt_pdf(path, output, password)

        self._run(
            work,
            "PDF encrypted.",
            progress_label="Encrypting PDF…",
            preview_path=output,
        )

    def decrypt_pdf(self):
        path = resolve_input_pdf(self._preview, self._settings)
        if not path:
            return
        password = self._decrypt_pw_var.get().strip()
        if not password:
            messagebox.showwarning("PDF Craft", "Enter the password.")
            return
        output = pick_output_pdf(self._settings, path, title="Save decrypted PDF", suffix="_decrypted")
        if not output:
            return

        def work():
            pdf_tools.decrypt_pdf(path, output, password)

        self._run(
            work,
            "PDF decrypted.",
            progress_label="Decrypting PDF…",
            preview_path=output,
        )
