"""Theme-aware colors for CustomTkinter and embedded tk panels."""

from __future__ import annotations

import sys

import customtkinter as ctk

# (light mode, dark mode)
TEXT_TITLE = ("gray10", "gray92")
TEXT_PRIMARY = ("gray15", "gray90")
TEXT_MUTED = ("gray45", "gray62")
TEXT_SECTION = ("gray30", "gray78")
SEPARATOR = ("gray78", "gray32")
PANEL_TK_BG = ("gray92", "gray14")
WORKING_FILE_BG = ("gray86", "gray22")
SASH_BG = ("gray78", "gray22")


def normalize_appearance(mode: str) -> str:
    value = (mode or "system").strip().lower()
    if value == "light":
        return "Light"
    if value == "dark":
        return "Dark"
    return "System"


def _detect_system() -> str:
    if sys.platform == "win32":
        try:
            import winreg

            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
            )
            value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
            return "Light" if value else "Dark"
        except OSError:
            pass
    return "Light"


def resolved_appearance() -> str:
    mode = ctk.get_appearance_mode().strip().lower()
    if mode == "light":
        return "Light"
    if mode == "dark":
        return "Dark"
    return _detect_system()


def pick(pair: tuple[str, str] | str) -> str:
    if isinstance(pair, str):
        return pair
    return pair[1] if resolved_appearance() == "Dark" else pair[0]


def apply_appearance(mode: str) -> str:
    normalized = normalize_appearance(mode)
    ctk.set_appearance_mode(normalized)
    return normalized


def themed_label(master, **kwargs) -> ctk.CTkLabel:
    kwargs.setdefault("fg_color", "transparent")
    return ctk.CTkLabel(master, **kwargs)


def panel_frame(master, **kwargs) -> ctk.CTkFrame:
    kwargs.setdefault("fg_color", PANEL_TK_BG)
    return ctk.CTkFrame(master, **kwargs)


def scrollable_frame(master, **kwargs) -> ctk.CTkScrollableFrame:
    kwargs.setdefault("fg_color", PANEL_TK_BG)
    label_fg = kwargs.pop("label_fg_color", PANEL_TK_BG)
    try:
        return ctk.CTkScrollableFrame(master, label_fg_color=label_fg, **kwargs)
    except TypeError:
        return ctk.CTkScrollableFrame(master, **kwargs)
