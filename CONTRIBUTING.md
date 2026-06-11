# Contributing to PDF Craft

Thank you for helping make PDF Craft a better open-source project.

## Quick links

| Topic | Document |
|-------|----------|
| Build & release | [docs/BUILD.md](docs/BUILD.md), [docs/RELEASE.md](docs/RELEASE.md) |
| CLI | [docs/CLI.md](docs/CLI.md) |
| Plugins | [docs/PLUGINS.md](docs/PLUGINS.md) |
| Security | [SECURITY.md](SECURITY.md) |
| Release verification | [docs/TRUST.md](docs/TRUST.md) |
| Changelog | [CHANGELOG.md](CHANGELOG.md) |

## Development setup

```bash
git clone https://github.com/Satan2049/pdf-craft.git
cd pdf-craft
py -3.12 -m venv .venv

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
ruff check .
```

## Architecture

- **`core/`** — PDF logic, settings, converters. No GUI imports.
- **`gui/`** — CustomTkinter UI. Calls into `core/`.
- **`cli.py`** — Command-line entry; shares `core/`.
- **`tests/`** — unittest for `core/` behavior.

Keep business logic out of widgets. Match existing naming and module boundaries.

## Pull requests

1. Fork the repo and branch from `main`.
2. One feature or fix per PR.
3. Add or update tests when changing `core/` behavior.
4. Update `CHANGELOG.md` under the next version section.
5. Run `ruff check .` and tests before opening the PR.
6. Describe what changed and how you tested it.

## Version bumps

When preparing a release, update:

- `gui/main_window.py` → `APP_VERSION`
- `pyproject.toml` → `version`
- `README.md` badge
- `CHANGELOG.md`
- Run `.\scripts\generate-sha256.ps1` after building `dist\PDFCraft.exe`

## Reporting bugs

Use the [bug report template](.github/ISSUE_TEMPLATE/bug_report.md). Include OS, Python version, PDF Craft version (window title), and steps to reproduce.

## Feature requests

Use the [feature request template](.github/ISSUE_TEMPLATE/feature_request.md) so we can agree on scope before large changes.

## Security

Do not file public issues for exploitable vulnerabilities. See [SECURITY.md](SECURITY.md).

## Code of conduct

This project follows the [Contributor Covenant](CODE_OF_CONDUCT.md).
