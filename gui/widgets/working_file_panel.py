"""Shows which PDF is active for batch tools."""

from __future__ import annotations

import os

import customtkinter as ctk

from gui.widgets.theme import TEXT_MUTED, TEXT_PRIMARY, WORKING_FILE_BG, themed_label


class WorkingFilePanel(ctk.CTkFrame):
    def __init__(self, parent, preview, settings, *, on_pick_file):
        super().__init__(parent, fg_color=WORKING_FILE_BG, corner_radius=8)
        self._preview = preview
        self._settings = settings
        self._on_pick_file = on_pick_file

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=10, pady=8)

        self._label = themed_label(
            row,
            text="",
            anchor="w",
            wraplength=300,
            justify="left",
            font=("Segoe UI", 12),
            text_color=TEXT_PRIMARY,
        )
        self._label.pack(side="left", fill="x", expand=True)

        self._btn_change = ctk.CTkButton(
            row,
            text="Change file",
            width=100,
            height=28,
            command=self._on_pick_file,
        )
        self._btn_change.pack(side="right", padx=(8, 0))

        self.refresh()

    def refresh(self) -> None:
        path = self._preview.current_path if self._preview else None
        if path:
            self._label.configure(text=f"Working on: {os.path.basename(path)}")
            self._btn_change.pack(side="right", padx=(8, 0))
        else:
            self._label.configure(
                text="No PDF open — use the editor or pick a file for batch tools."
            )
            self._btn_change.pack(side="right", padx=(8, 0))
