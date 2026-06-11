"""Editor preview: thumbnails, canvas tools, save, compress."""

from __future__ import annotations

import os
import tkinter as tk

import customtkinter as ctk
from tkinter import filedialog, messagebox

from core import compress
from core.document import PdfDocument
from core.settings import AppSettings, save_settings, touch_recent_file
from gui.page_canvas import PageCanvas
from gui.settings_dialog import SettingsDialog
from gui.thumbnail_strip import ThumbnailStrip
from gui.widgets.tool_helpers import initial_open_dir, remember_open_dir
from gui.widgets.async_worker import run_async
from gui.widgets.theme import (
    PANEL_TK_BG,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_TITLE,
    apply_appearance,
    panel_frame,
    scrollable_frame,
    themed_label,
)
from gui.widgets.ui_constants import (
    TOOL_ACTIVE_BORDER,
    TOOL_ACTIVE_FG,
    TOOL_ACTIVE_HOVER,
    TOOL_IDLE_BORDER,
    TOOL_IDLE_FG,
    TOOL_IDLE_HOVER,
)


class PreviewPanel(ctk.CTkFrame):
    """PDF editor panel with thumbnails, annotations, and page tools."""

    def __init__(self, parent, settings: AppSettings, main_window=None):
        super().__init__(parent, fg_color=PANEL_TK_BG)
        self._main = main_window
        self._settings = settings
        self._doc = PdfDocument()
        self._current_page = 0
        self._zoom = settings.normalized_zoom()
        self._fit_page = settings.fit_page_by_default
        self._reader_mode = False
        self._active_tool = PageCanvas.TOOL_NONE
        self._tool_buttons: dict[str, ctk.CTkButton] = {}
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
        self._refresh_empty_state()

    def set_reader_mode(self, enabled: bool) -> None:
        self._reader_mode = enabled
        if enabled:
            self.thumbs.pack_forget()
        else:
            self.thumbs.pack(side="left", fill="y", padx=(4, 0))
        if self._main:
            self._main.set_reader_mode(enabled)
        self._show_page()

    def _build(self) -> None:
        header = panel_frame(self)
        header.pack(fill="x", padx=8, pady=(8, 4))

        self._lbl_editor = themed_label(
            header,
            text="Editor",
            font=("Segoe UI", 18, "bold"),
            text_color=TEXT_TITLE,
        )
        self._lbl_editor.pack(side="left")
        self._lbl_editor_sub = themed_label(
            header,
            text="Quick edits on the open document",
            font=("Segoe UI", 11),
            text_color=TEXT_MUTED,
        )
        self._lbl_editor_sub.pack(side="left", padx=(10, 0))

        ctk.CTkButton(header, text="⚙", width=32, command=self._open_settings).pack(side="right", padx=2)
        self._btn_view = ctk.CTkButton(header, text="View ▾", width=64, command=self._show_view_menu)
        self._btn_view.pack(side="right", padx=2)
        ctk.CTkButton(header, text="Save", width=52, command=self._save).pack(side="right", padx=2)
        ctk.CTkButton(header, text="Close", width=56, command=self.close_pdf).pack(side="right", padx=2)
        ctk.CTkButton(header, text="Open", width=52, command=self.open_pdf).pack(side="right", padx=2)

        self._view_menu = tk.Menu(self, tearoff=0)
        self._view_menu.add_command(label="Focus mode", command=self._toggle_reader)
        self._view_menu.add_command(label="Fullscreen (F11)", command=self._toggle_fullscreen)

        self.lbl_file = themed_label(
            self,
            text="No file loaded",
            anchor="w",
            wraplength=560,
            text_color=TEXT_MUTED,
        )
        self.lbl_file.pack(fill="x", padx=10, pady=2)

        body = panel_frame(self)
        body.pack(fill="both", expand=True, padx=4, pady=4)

        self.thumbs = ThumbnailStrip(
            body,
            on_select=self._on_thumb_select,
            on_reorder=self._on_doc_modified,
        )
        self.thumbs.pack(side="left", fill="y", padx=(4, 0))

        right = panel_frame(body)
        right.pack(side="left", fill="both", expand=True, padx=4)

        self._build_toolbar(right)

        canvas_host = panel_frame(right)
        canvas_host.pack(fill="both", expand=True, pady=4)

        self.page_canvas = PageCanvas(canvas_host, on_modified=self._on_doc_modified)
        self.page_canvas.pack(fill="both", expand=True)

        self._empty_state = ctk.CTkFrame(canvas_host, fg_color=("gray90", "gray20"), corner_radius=12)
        themed_label(
            self._empty_state,
            text="No PDF open",
            font=("Segoe UI", 22, "bold"),
            text_color=TEXT_TITLE,
        ).pack(pady=(40, 8))
        themed_label(
            self._empty_state,
            text="Open a PDF or drop one onto the window",
            text_color=TEXT_MUTED,
            font=("Segoe UI", 13),
        ).pack(pady=(0, 16))
        ctk.CTkButton(
            self._empty_state,
            text="Open PDF",
            width=160,
            height=36,
            command=self.open_pdf,
        ).pack(pady=8)
        self._recent_frame = panel_frame(self._empty_state)
        self._recent_frame.pack(pady=(16, 24))

        nav = panel_frame(self)
        nav.pack(fill="x", padx=8, pady=4)

        self.btn_prev = ctk.CTkButton(nav, text="◀", width=36, command=self.prev_page)
        self.btn_prev.pack(side="left")
        self.lbl_page = themed_label(nav, text="— / —", width=80, text_color=TEXT_PRIMARY)
        self.lbl_page.pack(side="left", padx=4)
        self.btn_next = ctk.CTkButton(nav, text="▶", width=36, command=self.next_page)
        self.btn_next.pack(side="left")

        themed_label(nav, text="|", text_color=TEXT_MUTED).pack(side="left", padx=8)
        ctk.CTkButton(nav, text="−", width=32, command=self.zoom_out).pack(side="left")
        self.lbl_zoom = themed_label(nav, text="100%", width=72, text_color=TEXT_PRIMARY)
        self.lbl_zoom.pack(side="left", padx=4)
        ctk.CTkButton(nav, text="+", width=32, command=self.zoom_in).pack(side="left")

        self.btn_fit = ctk.CTkButton(nav, text="Fit", width=44, command=self._toggle_fit)
        self.btn_fit.pack(side="right", padx=2)

        self._set_nav_enabled(False)
        self._set_tool(PageCanvas.TOOL_NONE)
        if self._fit_page:
            self._style_toggle_button(self.btn_fit, active=True)
        self._refresh_empty_state()

        self.page_canvas.canvas.bind("<Control-MouseWheel>", self._on_ctrl_wheel)
        self.page_canvas.canvas.bind("<Control-Button-4>", lambda _e: self.zoom_in())
        self.page_canvas.canvas.bind("<Control-Button-5>", lambda _e: self.zoom_out())

    def _show_view_menu(self) -> None:
        try:
            x = self._btn_view.winfo_rootx()
            y = self._btn_view.winfo_rooty() + self._btn_view.winfo_height()
            self._view_menu.tk_popup(x, y)
        finally:
            self._view_menu.grab_release()

    def _build_toolbar(self, parent) -> None:
        bar = scrollable_frame(parent, orientation="horizontal", height=44)
        bar.pack(fill="x", pady=(0, 4))

        tools = [
            ("Select", PageCanvas.TOOL_NONE),
            ("Highlight", PageCanvas.TOOL_HIGHLIGHT),
            ("Rectangle", PageCanvas.TOOL_RECT),
            ("Text", PageCanvas.TOOL_TEXT),
            ("Crop", PageCanvas.TOOL_CROP),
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
            self._tool_buttons[tool] = btn
            self._editor_buttons.append(btn)

        themed_label(bar, text="|", text_color=TEXT_MUTED).pack(side="left", padx=4)

        actions = [
            ("Rot L", lambda: self._rotate("left")),
            ("Rot R", lambda: self._rotate("right")),
            ("Delete page", self._delete_page),
            ("Compress", self._compress_save),
        ]
        for label, cmd in actions:
            btn = ctk.CTkButton(bar, text=label, width=88, height=28, command=cmd)
            btn.pack(side="left", padx=2)
            self._editor_buttons.append(btn)

    def _style_tool_button(self, btn: ctk.CTkButton, *, active: bool) -> None:
        if active:
            btn.configure(
                fg_color=TOOL_ACTIVE_FG,
                hover_color=TOOL_ACTIVE_HOVER,
                border_width=2,
                border_color=TOOL_ACTIVE_BORDER,
            )
        else:
            btn.configure(
                fg_color=TOOL_IDLE_FG,
                hover_color=TOOL_IDLE_HOVER,
                border_width=0,
                border_color=TOOL_IDLE_BORDER,
            )

    def _style_toggle_button(self, btn: ctk.CTkButton, *, active: bool) -> None:
        self._style_tool_button(btn, active=active)

    def _set_tool(self, tool: str) -> None:
        self._active_tool = tool
        self.page_canvas.set_tool(tool)
        for key, btn in self._tool_buttons.items():
            self._style_tool_button(btn, active=key == tool)

    def _status(self, text: str, *, toast: bool = False) -> None:
        if self._main and hasattr(self._main, "status_bar"):
            self._main.status_bar.set_message(text)
            if toast:
                self._main.status_bar.toast(text)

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
        self.btn_fit.configure(state=state)

    def _refresh_empty_state(self) -> None:
        for w in self._recent_frame.winfo_children():
            w.destroy()

        if self._doc.page_count > 0:
            self._empty_state.place_forget()
            return

        self._empty_state.place(relx=0, rely=0, relwidth=1, relheight=1)
        self._empty_state.lift()

        recent = [p for p in self._settings.recent_files if os.path.isfile(p)]
        if not recent:
            return

        themed_label(
            self._recent_frame,
            text="Recent files",
            font=("Segoe UI", 12, "bold"),
            text_color=TEXT_MUTED,
        ).pack(anchor="w", padx=8, pady=(0, 4))

        for path in recent[:5]:
            name = os.path.basename(path)
            ctk.CTkButton(
                self._recent_frame,
                text=name,
                anchor="w",
                height=28,
                fg_color="transparent",
                hover_color=("gray85", "gray25"),
                command=lambda p=path: self.open_pdf(p),
            ).pack(fill="x", padx=8, pady=2)

    def _notify_document_changed(self) -> None:
        self._refresh_empty_state()
        if self._main:
            self._main.on_document_changed()

    def open_pdf(self, path: str | None = None) -> None:
        if not path:
            path = filedialog.askopenfilename(
                title="Open PDF",
                initialdir=initial_open_dir(self._settings),
                filetypes=[("PDF files", "*.pdf")],
            )
        if not path:
            return

        if self._doc.page_count and self._doc.modified:
            if not self._prompt_save_changes():
                return

        try:
            count = self._doc.open(path)
        except Exception as exc:
            messagebox.showerror("PDF Craft", f"Could not open PDF:\n{exc}")
            return

        remember_open_dir(self._settings, path)
        self._current_page = 0
        self._zoom = self._settings.normalized_zoom()
        self._fit_page = self._settings.fit_page_by_default
        if self._fit_page:
            self._style_toggle_button(self.btn_fit, active=True)
        self.thumbs.set_document(self._doc, 0)
        self._set_nav_enabled(count > 0)
        self._on_doc_modified()
        self._notify_document_changed()
        self._status(f"Opened {os.path.basename(path)}", toast=True)

    def load_path(self, path: str) -> None:
        if path and path.lower().endswith(".pdf"):
            self.open_pdf(path)

    def close_pdf(self) -> bool:
        if self._doc.page_count == 0:
            return True

        if self._doc.modified:
            answer = messagebox.askyesnocancel(
                "PDF Craft",
                "Save changes before closing?",
            )
            if answer is None:
                return False
            if answer:
                if not self._save(silent=False):
                    return False

        self._doc.close()
        self._current_page = 0
        self.thumbs.set_document(None, 0)
        self._set_nav_enabled(False)
        self.lbl_file.configure(text="No file loaded")
        self._show_page()
        self._notify_document_changed()
        self._status("Document closed")
        return True

    def _prompt_save_changes(self) -> bool:
        answer = messagebox.askyesnocancel("PDF Craft", "Save changes to the current document?")
        if answer is None:
            return False
        if answer:
            return self._save(silent=False)
        return True

    def _save(self, *, silent: bool = True) -> bool:
        if self._doc.page_count == 0:
            return False
        path = self._doc.path
        if not path or self._doc.modified:
            path = filedialog.asksaveasfilename(
                title="Save PDF",
                initialdir=initial_open_dir(self._settings),
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")],
            )
        if not path:
            return False
        try:
            self._doc.save(path)
            touch_recent_file(self._settings, path)
            save_settings(self._settings)
            self._on_doc_modified()
            self._status("Saved", toast=True)
            return True
        except Exception as exc:
            messagebox.showerror("PDF Craft", str(exc))
            return False

    def _compress_save(self) -> None:
        if self._doc.page_count == 0:
            return
        out = filedialog.asksaveasfilename(
            title="Save compressed PDF",
            initialdir=initial_open_dir(self._settings),
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
        )
        if not out:
            return

        src = self._doc.path
        if not src or self._doc.modified:
            if not self._save(silent=True):
                return
            src = self._doc.path
        if not src:
            return

        def work():
            compress.compress_pdf(src, out, preset="medium")

        def on_ok():
            self._status(f"Compressed PDF saved: {os.path.basename(out)}", toast=True)

        run_async(
            self.winfo_toplevel(),
            work,
            on_success=on_ok,
            on_error=lambda e: messagebox.showerror("PDF Craft", str(e)),
            busy_widgets=self._editor_buttons,
            status_bar=getattr(self._main, "status_bar", None),
            progress_label="Compressing PDF…",
        )

    def _rotate(self, direction: str) -> None:
        if self._doc.page_count == 0:
            return
        try:
            self._doc.rotate_pages([self._current_page], direction)
            self._on_doc_modified()
            self._status(f"Page rotated {'right' if direction == 'right' else 'left'}", toast=True)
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
            self._current_page = min(idx, max(0, self._doc.page_count - 1))
            self.thumbs.set_document(self._doc, self._current_page)
            self._on_doc_modified()
            self._status("Page deleted", toast=True)
        except Exception as exc:
            messagebox.showerror("PDF Craft", str(exc))

    def _open_settings(self) -> None:
        SettingsDialog(self.winfo_toplevel(), self._settings, self._apply_settings_from_dialog)

    def _apply_settings_from_dialog(self, settings: AppSettings) -> None:
        self._settings = settings
        apply_appearance(settings.appearance)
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
        self._style_toggle_button(self.btn_fit, active=self._fit_page)
        self._show_page()

    def _toggle_reader(self) -> None:
        self.set_reader_mode(not self._reader_mode)

    def _toggle_fullscreen(self) -> None:
        if self._main:
            self._main.toggle_window_fullscreen()

    def _on_ctrl_wheel(self, event) -> None:
        if event.delta > 0:
            self.zoom_in()
        else:
            self.zoom_out()
        return "break"

    def zoom_in(self) -> None:
        self._fit_page = False
        self._style_toggle_button(self.btn_fit, active=False)
        self._zoom = min(self._zoom + 0.25, 3.0)
        self._show_page()

    def zoom_out(self) -> None:
        self._fit_page = False
        self._style_toggle_button(self.btn_fit, active=False)
        self._zoom = max(self._zoom - 0.25, 0.5)
        self._show_page()

    def _show_page(self) -> None:
        total = self._doc.page_count
        if total == 0:
            self.lbl_page.configure(text="— / —")
            self.lbl_zoom.configure(text="100%")
            self.page_canvas.set_document(None, 0, self._zoom, fit_page=False)
            self._refresh_empty_state()
            return

        self._empty_state.place_forget()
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
