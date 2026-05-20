"""Tk canvas for page display and annotation drawing."""

from __future__ import annotations

import tkinter as tk
from typing import Callable, Optional

from PIL import ImageTk

from core import annotations
from core.document import PdfDocument


class PageCanvas(tk.Frame):
    """Renders the current page and supports rectangle-based tools."""

    TOOL_NONE = "none"
    TOOL_HIGHLIGHT = "highlight"
    TOOL_RECT = "rect"
    TOOL_TEXT = "text"
    TOOL_CROP = "crop"

    def __init__(self, parent, on_modified: Optional[Callable[[], None]] = None):
        super().__init__(parent, bg="#2b2b2b")
        self._on_modified = on_modified
        self._doc: PdfDocument | None = None
        self._page_index = 0
        self._zoom = 1.0
        self._fit_page = False
        self._tool = self.TOOL_NONE
        self._photo: tk.PhotoImage | None = None
        self._drag_start: tuple[int, int] | None = None
        self._rubber_id: int | None = None

        self.canvas = tk.Canvas(self, bg="#2b2b2b", highlightthickness=0, cursor="crosshair")
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda _e: self._redraw())
        self.canvas.bind("<ButtonPress-1>", self._on_press)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)

    def set_tool(self, tool: str) -> None:
        self._tool = tool
        cursor = "crosshair" if tool != self.TOOL_NONE else ""
        self.canvas.configure(cursor=cursor)

    def set_fit_page(self, enabled: bool) -> None:
        self._fit_page = enabled
        self._redraw()

    def viewport_size(self) -> tuple[int, int]:
        return max(self.canvas.winfo_width(), 1), max(self.canvas.winfo_height(), 1)

    def set_document(self, doc: PdfDocument | None, page_index: int, zoom: float, *, fit_page: bool = False) -> None:
        self._doc = doc
        self._page_index = page_index
        self._fit_page = fit_page
        self._zoom = zoom
        self._redraw()

    def _redraw(self) -> None:
        self.canvas.delete("all")
        if self._doc is None or self._doc.page_count == 0:
            self.canvas.create_text(
                20,
                20,
                text="Open a PDF to preview",
                anchor="nw",
                fill="#888888",
            )
            return

        zoom = self._zoom
        if self._fit_page:
            pw, ph = self._doc.page_dimensions(self._page_index)
            cw, ch = self.viewport_size()
            zoom = PdfDocument.fit_zoom(pw, ph, cw, ch)

        try:
            pil = self._doc.render_page_pil(self._page_index, zoom)
            self._photo = ImageTk.PhotoImage(pil)
            self._effective_zoom = zoom
        except Exception:
            return

        cw = max(self.canvas.winfo_width(), 1)
        ch = max(self.canvas.winfo_height(), 1)
        x = max((cw - self._photo.width()) // 2, 0)
        y = max((ch - self._photo.height()) // 2, 0)
        self.canvas.create_image(x, y, anchor="nw", image=self._photo, tags="page")
        self._img_bounds = (x, y, x + self._photo.width(), y + self._photo.height())

    def _canvas_to_image_coords(self, cx: int, cy: int) -> tuple[int, int] | None:
        if not hasattr(self, "_img_bounds"):
            return None
        x0, y0, x1, y1 = self._img_bounds
        if cx < x0 or cy < y0 or cx > x1 or cy > y1:
            return None
        return cx - x0, cy - y0

    def _on_press(self, event) -> None:
        if self._tool == self.TOOL_NONE or self._doc is None:
            return
        coords = self._canvas_to_image_coords(event.x, event.y)
        if coords is None:
            return
        self._drag_start = coords
        if self._rubber_id is not None:
            self.canvas.delete(self._rubber_id)
        self._rubber_id = self.canvas.create_rectangle(
            event.x,
            event.y,
            event.x,
            event.y,
            outline="#4fc3f7",
            width=2,
            tags="rubber",
        )

    def _on_drag(self, event) -> None:
        if self._drag_start is None or self._rubber_id is None:
            return
        x0, y0, _ = self._img_bounds
        sx, sy = self._drag_start
        self.canvas.coords(self._rubber_id, x0 + sx, y0 + sy, event.x, event.y)

    def _on_release(self, event) -> None:
        if self._drag_start is None or self._doc is None:
            return

        start = self._drag_start
        end = self._canvas_to_image_coords(event.x, event.y)
        self._drag_start = None
        if self._rubber_id is not None:
            self.canvas.delete(self._rubber_id)
            self._rubber_id = None
        if end is None:
            return

        img_w = self._photo.width() if self._photo else 1
        img_h = self._photo.height() if self._photo else 1
        page = self._doc.get_page(self._page_index)
        pdf_rect = PdfDocument.canvas_rect_to_pdf(
            start[0], start[1], end[0], end[1], img_w, img_h, page
        )

        try:
            if self._tool == self.TOOL_HIGHLIGHT:
                annotations.add_highlight(page, pdf_rect)
            elif self._tool == self.TOOL_RECT:
                annotations.add_rectangle(page, pdf_rect)
            elif self._tool == self.TOOL_TEXT:
                from tkinter import simpledialog

                text = simpledialog.askstring("Text note", "Enter text:", parent=self.winfo_toplevel())
                if text:
                    annotations.add_text_note(page, pdf_rect, text)
            elif self._tool == self.TOOL_CROP:
                self._doc.crop_page(self._page_index, pdf_rect)
            else:
                return
        except Exception as exc:
            from tkinter import messagebox

            messagebox.showerror("PDF Craft", str(exc), parent=self.winfo_toplevel())
            return

        if self._on_modified:
            self._on_modified()
        self._redraw()
