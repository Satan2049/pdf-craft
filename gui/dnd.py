"""Drag-and-drop setup compatible with CustomTkinter."""

from __future__ import annotations

import tkinter as tk
from typing import Callable


def setup_drag_drop(ctk_window, on_drop: Callable) -> bool:
    """
    Enable file drop on a CTk root window.

    CTk is not a tkinter.BaseWidget, so tkdnd must be loaded on the root and
    drop targets registered on plain tk.Frame children.
    """
    try:
        from tkinterdnd2 import DND_FILES
        from tkinterdnd2.TkinterDnD import _require

        _require(ctk_window)

        def _register(widget: tk.Misc) -> None:
            widget.drop_target_register(DND_FILES)
            widget.dnd_bind("<<Drop>>", on_drop)

        # Full-window target behind CTk widgets (empty areas / chrome)
        back = tk.Frame(ctk_window)
        back.place(relx=0, rely=0, relwidth=1, relheight=1)
        back.lower()
        _register(back)

        # Re-register when CTk adds children so stacked widgets can receive drops
        def _register_descendants(event=None):
            for child in ctk_window.winfo_children():
                if child is back:
                    continue
                try:
                    _register(child)
                except tk.TclError:
                    pass

        ctk_window.bind("<Map>", _register_descendants, add="+")
        _register_descendants()

        return True
    except Exception:
        return False
