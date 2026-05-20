"""Persistent application settings."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

CONFIG_DIR = Path.home() / ".pdf-craft"
CONFIG_FILE = CONFIG_DIR / "settings.json"


@dataclass
class AppSettings:
    appearance: str = "system"  # system | light | dark
    last_directory: str = ""
    default_zoom: float = 1.0
    tools_panel_width: int = 380  # pixels, left tools column
    fit_page_by_default: bool = False

    def normalized_zoom(self) -> float:
        return max(0.5, min(3.0, self.default_zoom))


def load_settings() -> AppSettings:
    if not CONFIG_FILE.exists():
        return AppSettings()
    try:
        data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        return AppSettings(
            appearance=data.get("appearance", "system"),
            last_directory=data.get("last_directory", ""),
            default_zoom=float(data.get("default_zoom", 1.0)),
            tools_panel_width=int(data.get("tools_panel_width", 380)),
            fit_page_by_default=bool(data.get("fit_page_by_default", False)),
        )
    except (json.JSONDecodeError, TypeError, ValueError):
        return AppSettings()


def save_settings(settings: AppSettings) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(asdict(settings), indent=2), encoding="utf-8")
