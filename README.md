# Vinyfire

![CI](https://github.com/eabc2318/Vinyfire/actions/workflows/dev.yml/badge.svg?branch=dev)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat&logo=python&logoColor=white)
![CLI](https://img.shields.io/badge/Interface-CLI-4EAA25?style=flat&logo=gnubash&logoColor=white)
![Ruff](https://img.shields.io/badge/Linter-Ruff-D7FF64?style=flat&logo=ruff&logoColor=black)
![pytest](https://img.shields.io/badge/Tests-pytest-0A9EDC?style=flat&logo=pytest&logoColor=white)
![License](https://img.shields.io/badge/License-GPL--3.0-blue?style=flat)
![Status](https://img.shields.io/badge/Status-In%20Development-orange?style=flat)

**Vinyfire** is a Python command-line interface (CLI) application for searching and downloading music (songs, albums, artists) directly from the terminal.

## Planned Features (MVP)

- **Music Search**: look up songs, albums, and artists from the CLI.
- **Downloader**: automated downloads via API to the configured directory.
- **JSON Configuration**: customizable download directory path, file format, and theme.

## Installation *(Coming Soon)*

```bash
pipx install vinyfire
```

## Usage *(Planned)*

```bash
# Manage configuration
vinyfire config list
vinyfire config set file_format flac
vinyfire config reset file_format
```

## Development & Testing

```bash
# 1. Create and activate a virtual environment (Ubuntu: install python3-venv if needed)
python3 -m venv .venv
source .venv/bin/activate

# 2. Install the package and dev tools
pip install -e ".[dev]"

# 3. Run tests with coverage
pytest --cov=vinyfire

# 4. Run linter and format check
ruff check .
ruff format --check .

# 5. Auto-format code
ruff format .

# 6. Generate API documentation
pdoc src/vinyfire -o docs/api

# 7. Build the package (.whl and .tar.gz)
python -m build
```

## Documentation

- [Design & Architecture](docs/conception.md)
- [CLI Commands](docs/commands.md)
- [Config Module](docs/config.md)
- [CI/CD Pipeline](docs/ci-cd.md)
- [Dependencies & Tooling](docs/dependencies.md)

## Project Structure

```text
vinyfire/
├── .github/
│   └── workflows/
│       ├── cd.yml
│       ├── ci.yml
│       ├── dev.yml
│       ├── main.yml
│       └── pr.yml
├── docs/
│   ├── ci-cd.md
│   ├── commands.md
│   ├── conception.md
│   ├── config.md
│   └── dependencies.md
├── src/
│   └── vinyfire/
│       ├── __init__.py
│       └── config.py
├── tests/
│   └── test_config.py
├── .gitignore
├── LICENSE
├── README.md
└── pyproject.toml
```

## License

This project is licensed under the [GNU General Public License v3.0 (GPL-3.0)](LICENSE).
