"""Editor preview: thumbnails, canvas tools, save, compress."""

from __future__ import annotations

import os

import customtkinter as ctk
from tkinter import filedialog, messagebox

from core import compress
from core.document import PdfDocument
from core.settings import AppSettings
from gui.page_canvas import PageCanvas
from gui.settings_dialog import SettingsDialog
from gui.thumbnail_strip import ThumbnailStrip
from gui.widgets.async_worker import run_async


class PreviewPanel(ctk.CTkFrame):
    """PDF editor panel with thumbnails, annotations, and page tools."""

    def __init__(self, parent, settings: AppSettings, main_window=None):
        super().__init__(parent, fg_color="transparent")
        self._main = main_window
        self._settings = settings
        self._doc = PdfDocument()
        self._current_page = 0
        self._zoom = settings.normalized_zoom()
        self._fit_page = settings.fit_page_by_default
        self._reader_mode = False
        self._active_tool = PageCanvas.TOOL_NONE
        self._editor_buttons: list[ctk.CTkButton] = []
        self._build()

    @property
    def current_path(self):
        return self._doc.path

    @property
    def document(self) -> PdfDocument:
        return self._doc

    def apply_settings(self, settings: AppSettings) -> None:
        self._settings = settings
        self._zoom = settings.normalized_zoom()
        self._fit_page = settings.fit_page_by_default
        self._show_page()

    def set_reader_mode(self, enabled: bool) -> None:
        """Hide thumbnails and tools column for full-page reading."""
        self._reader_mode = enabled
        if enabled:
            self.thumbs.pack_forget()
        else:
            self.thumbs.pack(side="left", fill="y", padx=(4, 0))
        if self._main:
            self._main.set_reader_mode(enabled)
        self.btn_focus.configure(text="Exit focus" if enabled else "Focus")
        self._show_page()

    def _build(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=8, pady=(8, 4))

        ctk.CTkLabel(header, text="Editor", font=("Segoe UI", 18, "bold")).pack(side="left")
        ctk.CTkButton(header, text="⚙", width=32, command=self._open_settings).pack(side="right", padx=2)
        ctk.CTkButton(header, text="Save", width=52, command=self._save).pack(side="right", padx=2)
        ctk.CTkButton(header, text="Open", width=52, command=self.open_pdf).pack(side="right", padx=2)
        ctk.CTkButton(header, text="F11", width=40, command=self._toggle_fullscreen).pack(side="right", padx=2)
        self.btn_focus = ctk.CTkButton(header, text="Focus", width=52, command=self._toggle_reader)
        self.btn_focus.pack(side="right", padx=2)
        self.btn_fit = ctk.CTkButton(header, text="Fit", width=44, command=self._toggle_fit)
        self.btn_fit.pack(side="right", padx=2)
        if self._fit_page:
            self.btn_fit.configure(fg_color=("#3b8ed0", "#1f538d"))

        self.lbl_file = ctk.CTkLabel(self, text="No file loaded", anchor="w", wraplength=480)
        self.lbl_file.pack(fill="x", padx=10, pady=2)

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=4, pady=4)

        self.thumbs = ThumbnailStrip(
            body,
            on_select=self._on_thumb_select,
            on_reorder=self._on_doc_modified,
        )
        self.thumbs.pack(side="left", fill="y", padx=(4, 0))

        right = ctk.CTkFrame(body, fg_color="transparent")
        right.pack(side="left", fill="both", expand=True, padx=4)

        self._build_toolbar(right)

        self.page_canvas = PageCanvas(right, on_modified=self._on_doc_modified)
        self.page_canvas.pack(fill="both", expand=True, pady=4)

        nav = ctk.CTkFrame(self, fg_color="transparent")
        nav.pack(fill="x", padx=8, pady=4)

        self.btn_prev = ctk.CTkButton(nav, text="◀", width=40, command=self.prev_page)
        self.btn_prev.pack(side="left")
        self.lbl_page = ctk.CTkLabel(nav, text="— / —")
        self.lbl_page.pack(side="left", expand=True)
        self.btn_next = ctk.CTkButton(nav, text="▶", width=40, command=self.next_page)
        self.btn_next.pack(side="right")

        zoom_row = ctk.CTkFrame(self, fg_color="transparent")
        zoom_row.pack(fill="x", padx=8, pady=(0, 8))
        ctk.CTkButton(zoom_row, text="−", width=36, command=self.zoom_out).pack(side="left")
        self.lbl_zoom = ctk.CTkLabel(zoom_row, text="100%")
        self.lbl_zoom.pack(side="left", expand=True)
        ctk.CTkButton(zoom_row, text="Fit", width=44, command=self._toggle_fit).pack(side="right", padx=2)
        ctk.CTkButton(zoom_row, text="+", width=36, command=self.zoom_in).pack(side="right")

        self._set_nav_enabled(False)

    def _build_toolbar(self, parent) -> None:
        bar = ctk.CTkScrollableFrame(parent, orientation="horizontal", height=44)
        bar.pack(fill="x", pady=(0, 4))

        tools = [
            ("Select", PageCanvas.TOOL_NONE),
            ("Highlight", PageCanvas.TOOL_HIGHLIGHT),
            ("Rectangle", PageCanvas.TOOL_RECT),
            ("Text", PageCanvas.TOOL_TEXT),
        ]
        for label, tool in tools:
            btn = ctk.CTkButton(
                bar,
                text=label,
                width=72,
                height=28,
                command=lambda t=tool: self._set_tool(t),
            )
            btn.pack(side="left", padx=2)
            self._editor_buttons.append(btn)

        actions = [
            ("Rot L", lambda: self._rotate("left")),
            ("Rot R", lambda: self._rotate("right")),
            ("Delete", self._delete_page),
            ("Crop", lambda: self._set_tool(PageCanvas.TOOL_CROP)),
            ("Compress", self._compress_save),
        ]
        for label, cmd in actions:
            btn = ctk.CTkButton(bar, text=label, width=72, height=28, command=cmd)
            btn.pack(side="left", padx=2)
            self._editor_buttons.append(btn)

    def _set_tool(self, tool: str) -> None:
        self._active_tool = tool
        self.page_canvas.set_tool(tool)

    def _on_thumb_select(self, index: int) -> None:
        self._current_page = index
        self._show_page()

    def _on_doc_modified(self) -> None:
        self.thumbs.refresh()
        self._show_page()
        name = self._doc.path or ""
        base = os.path.basename(name) if name else "Untitled"
        suffix = " *" if self._doc.modified else ""
        self.lbl_file.configure(text=f"{base}{suffix}")

    def _set_nav_enabled(self, enabled: bool) -> None:
        state = "normal" if enabled else "disabled"
        self.btn_prev.configure(state=state)
        self.btn_next.configure(state=state)

    def _initial_dir(self) -> str:
        if self._settings.last_directory and os.path.isdir(self._settings.last_directory):
            return self._settings.last_directory
        return os.path.expanduser("~")

    def open_pdf(self, path: str | None = None) -> None:
        if not path:
            path = filedialog.askopenfilename(
                title="Open PDF",
                initialdir=self._initial_dir(),
                filetypes=[("PDF files", "*.pdf")],
            )
        if not path:
            return

        try:
            count = self._doc.open(path)
        except Exception as exc:
            messagebox.showerror("PDF Craft", f"Could not open PDF:\n{exc}")
            return

        self._settings.last_directory = os.path.dirname(path)
        self._current_page = 0
        self._zoom = self._settings.normalized_zoom()
        self._fit_page = self._settings.fit_page_by_default
        self.thumbs.set_document(self._doc, 0)
        self._set_nav_enabled(count > 0)
        self._on_doc_modified()

    def load_path(self, path: str) -> None:
        if path and path.lower().endswith(".pdf"):
            self.open_pdf(path)

    def _save(self) -> None:
        if self._doc.page_count == 0:
            return
        path = self._doc.path
        if not path or self._doc.modified:
            path = filedialog.asksaveasfilename(
                title="Save PDF",
                initialdir=self._initial_dir(),
                defaultextension=".pdf",
                filetypes=[("PDF", "*.pdf")],
            )
        if not path:
            return
        try:
            self._doc.save(path)
            messagebox.showinfo("PDF Craft", "Saved.")
            self._on_doc_modified()
        except Exception as exc:
            messagebox.showerror("PDF Craft", str(exc))

    def _compress_save(self) -> None:
        if self._doc.page_count == 0:
            return
        out = filedialog.asksaveasfilename(
            title="Save compressed PDF",
            initialdir=self._initial_dir(),
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf")],
        )
        if not out:
            return

        src = self._doc.path
        if not src or self._doc.modified:
            src = filedialog.asksaveasfilename(
                title="Save source PDF for compression",
                initialdir=self._initial_dir(),
                defaultextension=".pdf",
                filetypes=[("PDF", "*.pdf")],
            )
            if not src:
                return
            try:
                self._doc.save(src)
            except Exception as exc:
                messagebox.showerror("PDF Craft", str(exc))
                return

        def work():
            compress.compress_pdf(src, out, preset="medium")

        run_async(
            self.winfo_toplevel(),
            work,
            on_success=lambda: messagebox.showinfo("PDF Craft", f"Compressed PDF saved:\n{out}"),
            on_error=lambda e: messagebox.showerror("PDF Craft", str(e)),
            busy_widgets=self._editor_buttons,
        )

    def _rotate(self, direction: str) -> None:
        if self._doc.page_count == 0:
            return
        try:
            self._doc.rotate_pages([self._current_page], direction)
            self._on_doc_modified()
        except Exception as exc:
            messagebox.showerror("PDF Craft", str(exc))

    def _delete_page(self) -> None:
        if self._doc.page_count == 0:
            return
        if not messagebox.askyesno("PDF Craft", f"Delete page {self._current_page + 1}?"):
            return
        try:
            idx = self._current_page
            self._doc.delete_pages([idx])
            self._current_page = min(idx, self._doc.page_count - 1)
            self.thumbs.set_document(self._doc, self._current_page)
            self._on_doc_modified()
        except Exception as exc:
            messagebox.showerror("PDF Craft", str(exc))

    def _open_settings(self) -> None:
        SettingsDialog(self.winfo_toplevel(), self._settings, self._apply_settings_from_dialog)

    def _apply_settings_from_dialog(self, settings: AppSettings) -> None:
        import customtkinter as ctk

        self._settings = settings
        ctk.set_appearance_mode(settings.appearance)
        self._zoom = settings.normalized_zoom()
        self._fit_page = settings.fit_page_by_default
        self._show_page()
        if self._main:
            self._main.on_settings_changed(settings)

    def prev_page(self) -> None:
        if self._current_page > 0:
            self._current_page -= 1
            self.thumbs.select_page(self._current_page)
            self._show_page()

    def next_page(self) -> None:
        if self._doc.page_count and self._current_page < self._doc.page_count - 1:
            self._current_page += 1
            self.thumbs.select_page(self._current_page)
            self._show_page()

    def _toggle_fit(self) -> None:
        self._fit_page = not self._fit_page
        self.btn_fit.configure(fg_color=("#3b8ed0", "#1f538d") if self._fit_page else ("#343638", "#343638"))
        self._show_page()

    def _toggle_reader(self) -> None:
        self.set_reader_mode(not self._reader_mode)

    def _toggle_fullscreen(self) -> None:
        if self._main:
            self._main.toggle_window_fullscreen()

    def zoom_in(self) -> None:
        self._fit_page = False
        self.btn_fit.configure(fg_color=("gray30", "gray30"))
        self._zoom = min(self._zoom + 0.25, 3.0)
        self._show_page()

    def zoom_out(self) -> None:
        self._fit_page = False
        self.btn_fit.configure(fg_color=("gray30", "gray30"))
        self._zoom = max(self._zoom - 0.25, 0.5)
        self._show_page()

    def _show_page(self) -> None:
        total = self._doc.page_count
        if total == 0:
            self.lbl_page.configure(text="— / —")
            self.page_canvas.set_document(None, 0, self._zoom, fit_page=False)
            return

        self.page_canvas.set_document(
            self._doc, self._current_page, self._zoom, fit_page=self._fit_page
        )
        self.page_canvas.set_tool(self._active_tool)
        self.lbl_page.configure(text=f"{self._current_page + 1} / {total}")
        if self._fit_page and hasattr(self.page_canvas, "_effective_zoom"):
            pct = int(self.page_canvas._effective_zoom * 100)
            self.lbl_zoom.configure(text=f"Fit ({pct}%)")
        else:
            self.lbl_zoom.configure(text=f"{int(self._zoom * 100)}%")
