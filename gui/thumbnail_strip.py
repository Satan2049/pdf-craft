"""Thumbnail sidebar with selection and drag-to-reorder."""

from __future__ import annotations

import customtkinter as ctk
from typing import Callable, Optional

from core.document import PdfDocument
from gui.widgets.theme import PANEL_TK_BG, TEXT_MUTED, TEXT_SECTION, scrollable_frame, themed_label


class ThumbnailStrip(ctk.CTkFrame):
    def __init__(
        self,
        parent,
        on_select: Callable[[int], None],
        on_reorder: Optional[Callable[[], None]] = None,
    ):
        super().__init__(parent, width=96, fg_color=PANEL_TK_BG)
        self._on_select = on_select
        self._on_reorder = on_reorder
        self._doc: PdfDocument | None = None
        self._selected = 0
        self._drag_src: int | None = None
        self._thumb_refs: list = []
        self._buttons: list[ctk.CTkButton] = []

        themed_label(
            self,
            text="Pages",
            font=("Segoe UI", 12, "bold"),
            text_color=TEXT_SECTION,
        ).pack(pady=(4, 2))

        self.scroll = scrollable_frame(self, width=88)
        self.scroll.pack(fill="both", expand=True, padx=2, pady=2)

        nav = ctk.CTkFrame(self, fg_color=PANEL_TK_BG)
        nav.pack(fill="x", pady=4)
        ctk.CTkButton(nav, text="↑", width=36, command=self._move_up).pack(side="left", padx=2)
        ctk.CTkButton(nav, text="↓", width=36, command=self._move_down).pack(side="right", padx=2)

        themed_label(
            self,
            text="Drag thumb to reorder",
            font=("Segoe UI", 9),
            text_color=TEXT_MUTED,
            wraplength=90,
        ).pack(pady=(0, 4))

    @property
    def selected_index(self) -> int:
        return self._selected

    def select_page(self, index: int) -> None:
        if self._doc and 0 <= index < self._doc.page_count:
            self._selected = index
            self.refresh()

    def set_document(self, doc: PdfDocument | None, select_index: int = 0) -> None:
        self._doc = doc
        self._selected = select_index
        self.refresh()

    def refresh(self) -> None:
        for w in self.scroll.winfo_children():
            w.destroy()
        self._thumb_refs.clear()
        self._buttons.clear()

        if self._doc is None or self._doc.page_count == 0:
            return

        for i in range(self._doc.page_count):
            try:
                pil = self._doc.render_thumbnail_pil(i)
                ctk_img = ctk.CTkImage(light_image=pil, dark_image=pil, size=(pil.width, pil.height))
                self._thumb_refs.append(ctk_img)
            except Exception:
                continue

            is_sel = i == self._selected
            btn = ctk.CTkButton(
                self.scroll,
                text=str(i + 1),
                image=self._thumb_refs[-1] if self._thumb_refs else None,
                compound="top",
                width=80,
                height=100,
                fg_color=("#3b8ed0" if is_sel else "transparent"),
                hover_color=("#36719f" if is_sel else "#333333"),
                command=lambda idx=i: self._select(idx),
            )
            btn.pack(pady=3)
            btn.bind("<ButtonPress-1>", lambda e, idx=i: self._start_drag(idx), add="+")
            btn.bind("<ButtonRelease-1>", lambda e, idx=i: self._end_drag(idx), add="+")
            self._buttons.append(btn)

    def _select(self, index: int) -> None:
        self._selected = index
        self.refresh()
        self._on_select(index)

    def _start_drag(self, index: int) -> None:
        self._drag_src = index

    def _end_drag(self, target: int) -> None:
        if self._doc is None or self._drag_src is None:
            self._drag_src = None
            return
        src = self._drag_src
        self._drag_src = None
        if src != target:
            self._doc.move_page(src, target)
            self._selected = target
            self.refresh()
            if self._on_reorder:
                self._on_reorder()
        self._on_select(self._selected)

    def _move_up(self) -> None:
        if self._doc is None or self._selected <= 0:
            return
        idx = self._selected
        self._doc.move_page(idx, idx - 1)
        self._selected = idx - 1
        self.refresh()
        if self._on_reorder:
            self._on_reorder()
        self._on_select(self._selected)

    def _move_down(self) -> None:
        if self._doc is None or self._selected >= self._doc.page_count - 1:
            return
        idx = self._selected
        self._doc.move_page(idx, idx + 1)
        self._selected = idx + 1
        self.refresh()
        if self._on_reorder:
            self._on_reorder()
        self._on_select(self._selected)
