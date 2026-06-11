import threading
from typing import Callable, Optional


def run_async(
    parent,
    task: Callable[[], None],
    *,
    on_success: Optional[Callable[[], None]] = None,
    on_error: Optional[Callable[[Exception], None]] = None,
    busy_widgets: Optional[list] = None,
    status_bar=None,
    progress_label: str = "Working…",
):
    """Run blocking work on a background thread; callbacks on the UI thread."""

    widgets = busy_widgets or []

    def _set_busy(disabled: bool):
        state = "disabled" if disabled else "normal"
        for w in widgets:
            try:
                w.configure(state=state)
            except Exception:
                pass

    def _worker():
        try:
            task()
            if on_success:
                parent.after(0, on_success)
        except Exception as exc:
            if on_error:
                parent.after(0, lambda: on_error(exc))
        finally:
            parent.after(0, lambda: _set_busy(False))

    if status_bar:
        status_bar.start_progress(progress_label)
    _set_busy(True)
    threading.Thread(target=_worker, daemon=True).start()
