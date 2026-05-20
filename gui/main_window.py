import os
import re
import sys
from pathlib import Path

import customtkinter as ctk

from core.settings import AppSettings, load_settings, save_settings
from gui.convert_tab import ConvertTab
from gui.dnd import setup_drag_drop
from gui.layout import ResizableMainLayout
from gui.ocr_tab import OcrTab
from gui.pdf_tab import PDFToolsTab
from gui.plugins_tab import PluginsTab
from gui.preview_panel import PreviewPanel

APP_VERSION = "1.0.0"


class MainWindow(ctk.CTk):

    def __init__(self):
        super().__init__()
        self.settings = load_settings()
        ctk.set_appearance_mode(self.settings.appearance)
        ctk.set_default_color_theme("blue")

        self.title(f"PDF Craft v{APP_VERSION}")
        self.geometry("1280x720")
        self.minsize(900, 640)
        self._set_window_icon()

        self._window_fullscreen = False
        self._reader_mode = False

        self._layout = ResizableMainLayout(
            self,
            self.settings,
            on_sash_moved=self._on_sash_moved,
        )
        self._layout.pack(fill="both", expand=True, padx=6, pady=6)
        self.after(100, lambda: self._layout.apply_tools_width(self.settings.tools_panel_width))

        tabview = ctk.CTkTabview(self._layout.tools_frame)
        tabview.pack(fill="both", expand=True, padx=6, pady=6)

        tab_tools = tabview.add("PDF Tools")
        tab_convert = tabview.add("Convert")
        tab_ocr = tabview.add("OCR")
        tab_plugins = tabview.add("Plugins")

        self._preview = PreviewPanel(self._layout.editor_frame, self.settings, main_window=self)
        self._preview.pack(fill="both", expand=True, padx=4, pady=4)

        PDFToolsTab(tab_tools, preview_panel=self._preview).pack(
            fill="both", expand=True, padx=8, pady=8
        )
        ConvertTab(tab_convert, preview_panel=self._preview).pack(
            fill="both", expand=True, padx=8, pady=8
        )
        OcrTab(tab_ocr, preview_panel=self._preview).pack(fill="both", expand=True, padx=8, pady=8)
        PluginsTab(tab_plugins).pack(fill="both", expand=True, padx=8, pady=8)

        self._dnd_enabled = setup_drag_drop(self, self._on_drop)

        self.bind("<F11>", self._on_f11)
        self.bind("<Escape>", self._on_escape)

    def _set_window_icon(self) -> None:
        if getattr(sys, "frozen", False):
            base = Path(sys._MEIPASS)
        else:
            base = Path(__file__).resolve().parent.parent
        icon = base / "assets" / "icon.ico"
        if not icon.is_file() or icon.read_bytes()[:4] == b"\x89PNG":
            return
        try:
            self.iconbitmap(str(icon))
        except Exception:
            pass

    def _on_sash_moved(self, width: int) -> None:
        self.settings.tools_panel_width = width
        save_settings(self.settings)

    def set_reader_mode(self, enabled: bool) -> None:
        self._reader_mode = enabled
        self._layout.set_tools_visible(not enabled)

    def toggle_window_fullscreen(self) -> None:
        self._window_fullscreen = not self._window_fullscreen
        self.attributes("-fullscreen", self._window_fullscreen)

    def on_settings_changed(self, settings: AppSettings) -> None:
        self.settings = settings
        save_settings(settings)
        self._layout.apply_tools_width(settings.tools_panel_width)
        self._preview.apply_settings(settings)

    def _on_f11(self, _event=None):
        self.toggle_window_fullscreen()
        return "break"

    def _on_escape(self, _event=None):
        if self._window_fullscreen:
            self.toggle_window_fullscreen()
            return "break"
        if self._reader_mode:
            self._preview.set_reader_mode(False)
            return "break"

    def _on_drop(self, event):
        raw = event.data
        if not raw:
            return
        paths = [p.strip("{}") for p in re.findall(r"\{[^}]+\}|\S+", raw)]
        for path in paths:
            path = path.strip('"')
            if os.path.isfile(path) and path.lower().endswith(".pdf"):
                self._preview.load_path(path)
                break
