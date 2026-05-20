"""Resizable split between tools panel and PDF editor."""

from __future__ import annotations

import tkinter as tk
from typing import Callable, Optional

import customtkinter as ctk

from core.settings import AppSettings


class ResizableMainLayout(tk.PanedWindow):
    """Horizontal split: tools (left) | editor (right), draggable sash."""

    MIN_TOOLS = 220
    MIN_EDITOR = 360

    def __init__(self, master, settings: AppSettings, on_sash_moved: Optional[Callable[[int], None]] = None):
        super().__init__(
            master,
            orient=tk.HORIZONTAL,
            sashrelief=tk.RAISED,
            sashwidth=8,
            opaqueresize=True,
        )
        self._settings = settings
        self._on_sash_moved = on_sash_moved
        self._saved_tools_width = max(settings.tools_panel_width, self.MIN_TOOLS)
        self._tools_hidden = False

        self._tools_host = tk.Frame(self)
        self._editor_host = tk.Frame(self)
        self.add(self._tools_host, minsize=self.MIN_TOOLS, width=self._saved_tools_width)
        self.add(self._editor_host, minsize=self.MIN_EDITOR)

        self.tools_frame = ctk.CTkFrame(self._tools_host, fg_color="transparent")
        self.tools_frame.pack(fill="both", expand=True)

        self.editor_frame = ctk.CTkFrame(self._editor_host, fg_color="transparent")
        self.editor_frame.pack(fill="both", expand=True)

        self.bind("<ButtonRelease-1>", self._on_sash_release)

    def _sash_x(self) -> int:
        try:
            return int(self.sash_coord(0)[0])
        except (tk.TclError, IndexError):
            return self._saved_tools_width

    def _set_sash_x(self, x: int) -> None:
        try:
            _, y = self.sash_coord(0)
            self.sash_place(0, max(0, x), y)
        except tk.TclError:
            pass

    def apply_tools_width(self, width: int) -> None:
        self._saved_tools_width = max(width, self.MIN_TOOLS)
        if not self._tools_hidden and self.winfo_exists():
            self._set_sash_x(self._saved_tools_width)

    def _on_sash_release(self, _event=None) -> None:
        if self._tools_hidden:
            return
        pos = self._sash_x()
        if pos >= self.MIN_TOOLS:
            self._saved_tools_width = pos
            if self._on_sash_moved:
                self._on_sash_moved(pos)

    def set_tools_visible(self, visible: bool) -> None:
        if visible == (not self._tools_hidden):
            return

        if visible:
            self._tools_hidden = False
            self.paneconfigure(self._tools_host, minsize=self.MIN_TOOLS)
            self.after(50, lambda: self.apply_tools_width(self._saved_tools_width))
        else:
            pos = self._sash_x()
            if pos >= self.MIN_TOOLS:
                self._saved_tools_width = pos
            self._tools_hidden = True
            self.paneconfigure(self._tools_host, minsize=0)
            self._set_sash_x(0)

    def tools_visible(self) -> bool:
        return not self._tools_hidden
