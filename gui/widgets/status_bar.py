"""Bottom status bar with progress and fading toast notifications."""

from __future__ import annotations

import customtkinter as ctk

from gui.widgets.theme import PANEL_TK_BG, TEXT_MUTED


class StatusBar(ctk.CTkFrame):
    TOAST_MS = 2000
    FADE_MS = 700
    FADE_STEPS = 14

    def __init__(self, parent):
        super().__init__(parent, height=28, corner_radius=0, fg_color=PANEL_TK_BG)
        self.pack_propagate(False)

        self._toast_after: str | None = None
        self._fade_after: str | None = None
        self._toast_window: ctk.CTkToplevel | None = None

        try:
            self._progress = ctk.CTkProgressBar(self, height=6, mode="indeterminate")
        except ValueError:
            self._progress = ctk.CTkProgressBar(self, height=6)
        self._label = ctk.CTkLabel(
            self,
            text="Ready",
            anchor="w",
            font=("Segoe UI", 11),
            text_color=TEXT_MUTED,
            fg_color="transparent",
        )
        self._label.pack(side="left", fill="x", expand=True, padx=10, pady=4)

    def set_message(self, text: str) -> None:
        self._label.configure(text=text)

    def start_progress(self, text: str) -> None:
        self.set_message(text)
        self._progress.pack(side="right", padx=8, pady=6, before=self._label)
        if hasattr(self._progress, "start"):
            self._progress.start()
        else:
            self._progress.set(0.35)

    def stop_progress(self) -> None:
        if hasattr(self._progress, "stop"):
            try:
                self._progress.stop()
            except Exception:
                pass
        self._progress.pack_forget()

    def toast(self, text: str, ms: int | None = None) -> None:
        self._cancel_toast()
        duration = self.TOAST_MS if ms is None else ms
        fade_start = max(0, duration - self.FADE_MS)

        tip = ctk.CTkToplevel(self)
        tip.overrideredirect(True)
        tip.attributes("-topmost", True)
        tip.configure(fg_color=("#e8e8e8", "#353535"))
        self._toast_window = tip

        label = ctk.CTkLabel(
            tip,
            text=text,
            font=("Segoe UI", 11, "bold"),
            corner_radius=8,
            padx=14,
            pady=6,
        )
        label.pack()
        tip.update_idletasks()

        bar_x = self.winfo_rootx()
        bar_y = self.winfo_rooty()
        tip_w = tip.winfo_reqwidth()
        tip.geometry(f"+{bar_x + (self.winfo_width() - tip_w) // 2}+{bar_y - tip.winfo_reqheight() - 8}")
        tip.attributes("-alpha", 1.0)

        self._toast_after = self.after(fade_start, lambda: self._fade_toast(tip, self.FADE_STEPS))

    def _fade_toast(self, tip: ctk.CTkToplevel, step: int) -> None:
        if not tip.winfo_exists():
            self._toast_window = None
            return
        alpha = max(0.0, step / self.FADE_STEPS)
        try:
            tip.attributes("-alpha", alpha)
        except Exception:
            tip.destroy()
            self._toast_window = None
            return
        if step <= 0:
            tip.destroy()
            self._toast_window = None
            return
        self._fade_after = self.after(
            self.FADE_MS // self.FADE_STEPS,
            lambda: self._fade_toast(tip, step - 1),
        )

    def _cancel_toast(self) -> None:
        if self._toast_after:
            self.after_cancel(self._toast_after)
            self._toast_after = None
        if self._fade_after:
            self.after_cancel(self._fade_after)
            self._fade_after = None
        if self._toast_window and self._toast_window.winfo_exists():
            self._toast_window.destroy()
        self._toast_window = None
