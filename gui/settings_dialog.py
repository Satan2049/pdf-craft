"""Application settings dialog."""

from __future__ import annotations

import customtkinter as ctk

from core.settings import AppSettings, save_settings
from gui.widgets.theme import apply_appearance, normalize_appearance


class SettingsDialog(ctk.CTkToplevel):
    def __init__(self, parent, settings: AppSettings, on_save):
        super().__init__(parent)
        self._settings = settings
        self._on_save = on_save

        self.title("PDF Craft Settings")
        self.geometry("420x340")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        pad = {"padx": 16, "pady": 8}

        ctk.CTkLabel(self, text="Appearance", font=("Segoe UI", 14, "bold")).pack(anchor="w", **pad)
        self.appearance = ctk.CTkOptionMenu(self, values=["System", "Light", "Dark"])
        self.appearance.set(normalize_appearance(settings.appearance))
        self.appearance.pack(fill="x", padx=16)

        ctk.CTkLabel(self, text="Default zoom (%)", font=("Segoe UI", 14, "bold")).pack(anchor="w", **pad)
        self.zoom_var = ctk.StringVar(value=f"{int(settings.default_zoom * 100)}")
        ctk.CTkEntry(self, textvariable=self.zoom_var).pack(fill="x", padx=16)

        ctk.CTkLabel(self, text="Tools panel width (px)", font=("Segoe UI", 14, "bold")).pack(anchor="w", **pad)
        self.tools_width_var = ctk.StringVar(value=str(settings.tools_panel_width))
        ctk.CTkEntry(self, textvariable=self.tools_width_var).pack(fill="x", padx=16)

        self.fit_default = ctk.CTkCheckBox(self, text="Fit page to view when opening PDFs")
        if settings.fit_page_by_default:
            self.fit_default.select()
        self.fit_default.pack(anchor="w", padx=16, pady=8)

        ctk.CTkLabel(
            self,
            text="Shortcuts: Ctrl+O open, Ctrl+S save, Ctrl+W close, ←/→ pages, Delete page. "
            "View menu: Focus and F11 fullscreen.",
            text_color="gray",
            wraplength=380,
            justify="left",
        ).pack(anchor="w", padx=16, pady=(0, 8))

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=16)
        ctk.CTkButton(row, text="Cancel", command=self.destroy, width=100).pack(side="right", padx=4)
        ctk.CTkButton(row, text="Save", command=self._save, width=100).pack(side="right", padx=4)

    def _save(self) -> None:
        from tkinter import messagebox

        try:
            zoom_pct = int(self.zoom_var.get().strip().rstrip("%"))
            zoom = zoom_pct / 100.0
            tools_w = int(self.tools_width_var.get().strip())
        except ValueError:
            messagebox.showerror("Settings", "Invalid number in zoom or panel width.", parent=self)
            return

        self._settings.appearance = normalize_appearance(self.appearance.get())
        self._settings.default_zoom = max(0.5, min(3.0, zoom))
        self._settings.tools_panel_width = max(220, min(800, tools_w))
        self._settings.fit_page_by_default = bool(self.fit_default.get())
        apply_appearance(self._settings.appearance)
        save_settings(self._settings)
        self._on_save(self._settings)
        self.destroy()
