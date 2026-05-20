"""Load optional tools from ~/.pdf-craft/plugins/*.py"""

from __future__ import annotations

import importlib.util
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List

PLUGIN_DIR = Path.home() / ".pdf-craft" / "plugins"


@dataclass
class PluginTool:
    name: str
    description: str
    run: Callable[[], None]


class PluginRegistry:
    def __init__(self):
        self.tools: list[PluginTool] = []

    def add_tool(self, name: str, description: str, run: Callable[[], None]) -> None:
        self.tools.append(PluginTool(name=name, description=description, run=run))


def load_plugins(registry: PluginRegistry) -> List[str]:
    """
    Import each *.py in the plugin directory that defines register(registry).
    Returns list of error messages for plugins that failed to load.
    """
    errors: list[str] = []
    PLUGIN_DIR.mkdir(parents=True, exist_ok=True)

    for path in sorted(PLUGIN_DIR.glob("*.py")):
        if path.name.startswith("_"):
            continue
        try:
            spec = importlib.util.spec_from_file_location(f"pdfcraft_plugin_{path.stem}", path)
            if spec is None or spec.loader is None:
                continue
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            register = getattr(module, "register", None)
            if not callable(register):
                errors.append(f"{path.name}: missing register(registry) function")
                continue
            register(registry)
        except Exception as exc:
            errors.append(f"{path.name}: {exc}")

    return errors


def default_plugin_example_text() -> str:
    return f'''# Save as {PLUGIN_DIR / "hello_plugin.py"}
def register(registry):
    def run():
        print("Hello from PDF Craft plugin!")

    registry.add_tool(
        name="Hello Plugin",
        description="Example plugin — prints to console",
        run=run,
    )
'''
