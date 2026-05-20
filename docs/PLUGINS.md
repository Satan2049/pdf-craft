# PDF Craft plugins

Add custom tools by placing Python files in:

```
~/.pdf-craft/plugins/
```

Each plugin must define:

```python
def register(registry):
    def my_action():
        print("Hello from a plugin")

    registry.add_tool(
        name="My Tool",
        description="What this tool does",
        run=my_action,
    )
```

Click **Reload plugins** in the Plugins tab after adding or editing files.

## Notes

- Plugins run with full access to your system — only install code you trust.
- Use the **Show example code** button in the app for a starter template.
- Plugins can import `core` modules (`pdf_tools`, `compress`, etc.) when PDF Craft is run from source.
