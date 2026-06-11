"""Resizable split between tools panel and PDF editor."""



from __future__ import annotations



import tkinter as tk

from typing import Callable, Optional



import customtkinter as ctk



from core.settings import AppSettings

from gui.widgets.theme import PANEL_TK_BG, SASH_BG, pick





class ResizableMainLayout(tk.PanedWindow):

    """Horizontal split: tools (left) | editor (right), draggable sash."""



    MIN_TOOLS = 220

    MIN_EDITOR = 360



    def __init__(self, master, settings: AppSettings, on_sash_moved: Optional[Callable[[int], None]] = None):

        super().__init__(

            master,

            orient=tk.HORIZONTAL,

            sashrelief=tk.FLAT,

            sashwidth=3,

            sashpad=0,

            bd=0,

            bg=pick(SASH_BG),

            opaqueresize=True,

            showhandle=False,

        )

        self._settings = settings

        self._on_sash_moved = on_sash_moved

        self._saved_tools_width = max(settings.tools_panel_width, self.MIN_TOOLS)

        self._tools_hidden = False



        panel_bg = pick(PANEL_TK_BG)

        self._tools_host = tk.Frame(self, bg=panel_bg)

        self._editor_host = tk.Frame(self, bg=panel_bg)

        self.add(self._tools_host, minsize=self.MIN_TOOLS, width=self._saved_tools_width)

        self.add(self._editor_host, minsize=self.MIN_EDITOR)



        self.tools_frame = ctk.CTkFrame(self._tools_host, fg_color=PANEL_TK_BG)

        self.tools_frame.pack(fill="both", expand=True)



        self.editor_frame = ctk.CTkFrame(self._editor_host, fg_color=PANEL_TK_BG)

        self.editor_frame.pack(fill="both", expand=True)



        self.bind("<ButtonRelease-1>", self._on_sash_release, add="+")



    def apply_theme(self) -> None:

        panel_bg = pick(PANEL_TK_BG)

        sash_bg = pick(SASH_BG)

        self.configure(bg=sash_bg)

        self._tools_host.configure(bg=panel_bg)

        self._editor_host.configure(bg=panel_bg)



    def _reset_cursor(self) -> None:

        root = self.winfo_toplevel()

        try:

            root.configure(cursor="")

        except tk.TclError:

            pass

        try:

            self.configure(cursor="")

        except tk.TclError:

            pass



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

        self.after_idle(self._reset_cursor)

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


