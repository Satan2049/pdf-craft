import customtkinter as ctk
from tkinter import messagebox

from core.plugins import PLUGIN_DIR, PluginRegistry, default_plugin_example_text, load_plugins


class PluginsTab(ctk.CTkFrame):
    """Run tools registered by user plugins."""

    def __init__(self, parent):
        super().__init__(parent)
        self.configure(fg_color="transparent")
        self._registry = PluginRegistry()
        self._build()

    def _build(self):
        ctk.CTkLabel(self, text="Plugins", font=("Segoe UI", 22, "bold")).pack(pady=10)

        ctk.CTkLabel(
            self,
            text=f"Drop Python files into:\n{PLUGIN_DIR}",
            wraplength=420,
            justify="left",
        ).pack(padx=16, pady=4)

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=8)
        ctk.CTkButton(row, text="Reload plugins", command=self._reload).pack(side="left", padx=4)
        ctk.CTkButton(row, text="Show example code", command=self._show_example).pack(side="left", padx=4)

        self.scroll = ctk.CTkScrollableFrame(self)
        self.scroll.pack(fill="both", expand=True, padx=12, pady=8)

        self._reload()

    def _reload(self):
        for w in self.scroll.winfo_children():
            w.destroy()
        self._registry = PluginRegistry()
        errors = load_plugins(self._registry)

        if not self._registry.tools:
            ctk.CTkLabel(self.scroll, text="No plugins loaded.", text_color="gray").pack(pady=8)
        else:
            for tool in self._registry.tools:
                frame = ctk.CTkFrame(self.scroll)
                frame.pack(fill="x", pady=4)
                ctk.CTkLabel(frame, text=tool.name, font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=8, pady=2)
                ctk.CTkLabel(frame, text=tool.description, wraplength=380).pack(anchor="w", padx=8)
                ctk.CTkButton(
                    frame,
                    text="Run",
                    width=80,
                    command=lambda t=tool: self._run_tool(t),
                ).pack(anchor="e", padx=8, pady=6)

        if errors:
            ctk.CTkLabel(self.scroll, text="Errors:", text_color="orange").pack(anchor="w", pady=(8, 2))
            for err in errors:
                ctk.CTkLabel(self.scroll, text=f"• {err}", wraplength=400, justify="left").pack(anchor="w")

    def _run_tool(self, tool):
        try:
            tool.run()
        except Exception as exc:
            messagebox.showerror("PDF Craft", f"{tool.name} failed:\n{exc}")

    def _show_example(self):
        win = ctk.CTkToplevel(self)
        win.title("Plugin example")
        win.geometry("520x320")
        text = ctk.CTkTextbox(win)
        text.pack(fill="both", expand=True, padx=10, pady=10)
        text.insert("1.0", default_plugin_example_text())
        text.configure(state="disabled")
