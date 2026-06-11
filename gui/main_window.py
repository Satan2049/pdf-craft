import os
import re
import sys
import tkinter as tk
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
from gui.widgets.status_bar import StatusBar
from gui.widgets.theme import apply_appearance

APP_VERSION = "1.2.0"


class MainWindow(ctk.CTk):

    def __init__(self):
        super().__init__()
        self.settings = load_settings()
        apply_appearance(self.settings.appearance)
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
        self._layout.pack(fill="both", expand=True, padx=6, pady=(6, 0))
        self._layout.apply_theme()
        self.after(100, lambda: self._layout.apply_tools_width(self.settings.tools_panel_width))

        tabview = ctk.CTkTabview(self._layout.tools_frame)
        tabview.pack(fill="both", expand=True, padx=6, pady=6)

        tab_tools = tabview.add("PDF Tools")
        tab_convert = tabview.add("Convert")
        tab_ocr = tabview.add("OCR")
        tab_plugins = tabview.add("Plugins")

        self._preview = PreviewPanel(self._layout.editor_frame, self.settings, main_window=self)
        self._preview.pack(fill="both", expand=True, padx=4, pady=4)

        self._pdf_tab = PDFToolsTab(
            tab_tools, preview_panel=self._preview, settings=self.settings, main_window=self
        )
        self._pdf_tab.pack(fill="both", expand=True, padx=4, pady=4)

        self._convert_tab = ConvertTab(
            tab_convert, preview_panel=self._preview, settings=self.settings, main_window=self
        )
        self._convert_tab.pack(fill="both", expand=True, padx=4, pady=4)

        self._ocr_tab = OcrTab(
            tab_ocr, preview_panel=self._preview, settings=self.settings, main_window=self
        )
        self._ocr_tab.pack(fill="both", expand=True, padx=4, pady=4)

        PluginsTab(tab_plugins).pack(fill="both", expand=True, padx=8, pady=8)

        self.status_bar = StatusBar(self)
        self.status_bar.pack(fill="x", side="bottom")

        self._dnd_enabled = setup_drag_drop(self, self._on_drop)

        self._bind_shortcuts()

    def _bind_shortcuts(self) -> None:
        self.bind("<F11>", self._on_f11)
        self.bind("<Escape>", self._on_escape)
        self.bind_all("<Control-o>", self._shortcut_open)
        self.bind_all("<Control-O>", self._shortcut_open)
        self.bind_all("<Control-s>", self._shortcut_save)
        self.bind_all("<Control-S>", self._shortcut_save)
        self.bind_all("<Control-w>", self._shortcut_close)
        self.bind_all("<Control-W>", self._shortcut_close)
        self.bind_all("<Left>", self._shortcut_prev)
        self.bind_all("<Right>", self._shortcut_next)
        self.bind_all("<Delete>", self._shortcut_delete)

    def _editing_text(self) -> bool:
        focus = self.focus_get()
        return isinstance(focus, (ctk.CTkEntry, ctk.CTkTextbox, tk.Entry, tk.Text))

    def _shortcut_open(self, _event=None):
        self._preview.open_pdf()
        return "break"

    def _shortcut_save(self, _event=None):
        self._preview._save()
        return "break"

    def _shortcut_close(self, _event=None):
        self._preview.close_pdf()
        return "break"

    def _shortcut_prev(self, _event=None):
        if self._editing_text():
            return
        self._preview.prev_page()
        return "break"

    def _shortcut_next(self, _event=None):
        if self._editing_text():
            return
        self._preview.next_page()
        return "break"

    def _shortcut_delete(self, _event=None):
        if self._editing_text():
            return
        self._preview._delete_page()
        return "break"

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
        apply_appearance(settings.appearance)
        save_settings(settings)
        self._layout.apply_theme()
        self._layout.apply_tools_width(settings.tools_panel_width)
        self._preview.apply_settings(settings)

    def on_document_changed(self) -> None:
        self._pdf_tab.refresh_working_file()
        self._convert_tab.refresh_working_file()
        self._ocr_tab.refresh_working_file()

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
