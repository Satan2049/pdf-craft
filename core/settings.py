"""Persistent application settings."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

CONFIG_DIR = Path.home() / ".pdf-craft"
CONFIG_FILE = CONFIG_DIR / "settings.json"
MAX_RECENT_FILES = 5


@dataclass
class AppSettings:
    appearance: str = "System"  # System | Light | Dark
    last_directory: str = ""
    last_output_directory: str = ""
    default_zoom: float = 1.0
    tools_panel_width: int = 300
    fit_page_by_default: bool = True
    recent_files: list[str] = field(default_factory=list)

    def normalized_zoom(self) -> float:
        return max(0.5, min(3.0, self.default_zoom))


def touch_recent_file(settings: AppSettings, path: str) -> None:
    path = str(Path(path).resolve())
    recent = [p for p in settings.recent_files if p != path]
    recent.insert(0, path)
    settings.recent_files = recent[:MAX_RECENT_FILES]


def _normalize_appearance(value: str) -> str:
    mode = (value or "system").strip().lower()
    if mode == "light":
        return "Light"
    if mode == "dark":
        return "Dark"
    return "System"


def load_settings() -> AppSettings:
    if not CONFIG_FILE.exists():
        return AppSettings()
    try:
        data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        recent = data.get("recent_files", [])
        if not isinstance(recent, list):
            recent = []
        return AppSettings(
            appearance=_normalize_appearance(data.get("appearance", "system")),
            last_directory=data.get("last_directory", ""),
            last_output_directory=data.get("last_output_directory", ""),
            default_zoom=float(data.get("default_zoom", 1.0)),
            tools_panel_width=int(data.get("tools_panel_width", 300)),
            fit_page_by_default=bool(data.get("fit_page_by_default", True)),
            recent_files=[str(p) for p in recent[:MAX_RECENT_FILES]],
        )
    except (json.JSONDecodeError, TypeError, ValueError):
        return AppSettings()


def save_settings(settings: AppSettings) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(asdict(settings), indent=2), encoding="utf-8")
