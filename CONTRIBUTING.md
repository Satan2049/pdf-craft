# Contributing to PDF Craft

Thank you for your interest in contributing.

## Development setup

```bash
git clone https://github.com/Satan2049/pdf-craft.git
cd pdf-craft
python -m venv .venv

# Windows
.venv\Scripts\activate

pip install -r requirements.txt
pip install ruff pytest
python main.py
python main.py cli --help
```

## Running tests

```bash
python -m unittest discover -s tests -v
```

## Code style

- Match existing patterns: logic in `core/`, UI in `gui/`, no UI imports in `core/`.
- Use `os.path.join` for paths; 1-based page numbers in the UI.
- Run `ruff check .` before opening a PR.

## Pull requests

1. Fork the repo and create a branch from `main`.
2. Keep changes focused; one feature or fix per PR.
3. Add or update tests when changing `core/` behavior.
4. Update `CHANGELOG.md` under **Unreleased** (or the next version section).
5. Describe what changed and how you tested it.

## Reporting bugs

Use the [bug report template](.github/ISSUE_TEMPLATE/bug_report.md) and include your OS, Python version, and steps to reproduce.

## Feature requests

Open an issue with the [feature request template](.github/ISSUE_TEMPLATE/feature_request.md) so we can discuss scope before large PRs.
