"""Shared helpers for tool tabs (paths, dialogs, async runs)."""

from __future__ import annotations

import os
from tkinter import filedialog, messagebox

from core.settings import AppSettings, save_settings, touch_recent_file
from gui.widgets.async_worker import run_async


def initial_open_dir(settings: AppSettings) -> str:
    if settings.last_directory and os.path.isdir(settings.last_directory):
        return settings.last_directory
    return os.path.expanduser("~")


def initial_output_dir(settings: AppSettings, source_path: str | None = None) -> str:
    if settings.last_output_directory and os.path.isdir(settings.last_output_directory):
        return settings.last_output_directory
    if source_path:
        parent = os.path.dirname(source_path)
        if os.path.isdir(parent):
            return parent
    return initial_open_dir(settings)


def remember_open_dir(settings: AppSettings, path: str) -> None:
    settings.last_directory = os.path.dirname(path)
    touch_recent_file(settings, path)
    save_settings(settings)


def remember_output_path(settings: AppSettings, path: str) -> None:
    settings.last_output_directory = os.path.dirname(path)
    save_settings(settings)


def suggest_output_pdf(source: str, suffix: str) -> str:
    base, ext = os.path.splitext(os.path.basename(source))
    folder = os.path.dirname(source)
    return os.path.join(folder, f"{base}{suffix}{ext}")


def resolve_input_pdf(
    preview,
    settings: AppSettings,
    *,
    title: str = "Select PDF",
    allow_pick: bool = True,
) -> str | None:
    if preview and preview.current_path:
        return preview.current_path
    if not allow_pick:
        messagebox.showwarning("PDF Craft", "Open a PDF in the editor first, or pick a file.")
        return None
    path = filedialog.askopenfilename(
        title=title,
        initialdir=initial_open_dir(settings),
        filetypes=[("PDF files", "*.pdf")],
    )
    if path:
        remember_open_dir(settings, path)
        if preview:
            preview.load_path(path)
    return path or None


def pick_output_pdf(
    settings: AppSettings,
    source: str,
    *,
    title: str,
    suffix: str,
) -> str | None:
    initial = suggest_output_pdf(source, suffix)
    path = filedialog.asksaveasfilename(
        title=title,
        initialdir=initial_output_dir(settings, source),
        initialfile=os.path.basename(initial),
        defaultextension=".pdf",
        filetypes=[("PDF files", "*.pdf")],
    )
    if path:
        remember_output_path(settings, path)
    return path or None


def pick_output_dir(settings: AppSettings, source: str | None, *, title: str) -> str | None:
    path = filedialog.askdirectory(
        title=title,
        initialdir=initial_output_dir(settings, source),
    )
    if path:
        settings.last_output_directory = path
        save_settings(settings)
    return path or None


def run_tool_task(
    window,
    *,
    work,
    busy_widgets: list,
    progress_label: str,
    success_message: str,
    on_success_extra=None,
    preview_path: str | None = None,
    preview=None,
):
    status = getattr(window, "status_bar", None)

    def on_ok():
        if status:
            status.stop_progress()
            status.set_message(success_message)
            status.toast(success_message.split("\n")[0])
        if preview_path and preview:
            preview.load_path(preview_path)
        if on_success_extra:
            on_success_extra()

    def on_err(exc: Exception):
        if status:
            status.stop_progress()
            status.set_message("Error")
        messagebox.showerror("PDF Craft", str(exc))

    if status:
        status.start_progress(progress_label)

    run_async(
        window,
        work,
        on_success=on_ok,
        on_error=on_err,
        busy_widgets=busy_widgets,
    )
