<div align="center">

```text
 __     ___             __ _
 \ \   / (_)_ __  _   _/ _(_)_ __ ___
  \ \ / /| | '_ \| | | | |_| | '__/ _ \
   \ V / | | | | | |_| |  _| | | |  __/
    \_/  |_|_| |_|\__, |_| |_|_|  \___|
                  |___/
```

### Search and download music — straight from your terminal. *(Local library & audio player coming soon.)*

![CI](https://github.com/eabc2318/Vinyfire/actions/workflows/dev.yml/badge.svg?branch=dev)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat&logo=python&logoColor=white)
![CLI](https://img.shields.io/badge/Interface-CLI-4EAA25?style=flat&logo=gnubash&logoColor=white)
![Ruff](https://img.shields.io/badge/Linter-Ruff-D7FF64?style=flat&logo=ruff&logoColor=black)
![pytest](https://img.shields.io/badge/Tests-pytest-0A9EDC?style=flat&logo=pytest&logoColor=white)
![License](https://img.shields.io/badge/License-GPL--3.0-blue?style=flat)
![Status](https://img.shields.io/badge/Status-In%20Development-orange?style=flat)

[Features](#features) •
[Preview](#preview) •
[Quick Start](#quick-start) •
[Commands](#commands) •
[Architecture](#architecture) •
[Roadmap](#roadmap) •
[Docs](#documentation)

</div>

---

## Why Vinyfire?

No bloated desktop apps, no browser tabs, no distractions. **Vinyfire** is a lightweight, modular Python CLI built for developers and music lovers who live in the terminal.

## Features

| Feature | Description |
| :--- | :--- |
| **Interactive Shell & One-Shot CLI** | Launch `vinyfire` for an interactive `vinyfire>` session, or pipe single commands directly from your shell. |
| **Smart Search & Filtering** | Look up songs and albums, then narrow down results by title or artist (partial or strict matching). |
| **Automated Downloads & Cover Art** | Download individual tracks or full albums in parallel with automatic cover artwork embedding *(currently supports `m4a` format only)*. |
| **Persistent JSON Config** | Customize your download directory, audio format *(currently `m4a` only)*, and CLI theme via simple `config` commands. |
| **Local Library & Terminal Player** *(Not yet implemented)* | Upcoming modules to browse your downloaded catalog and play tracks directly in the terminal — no audio player is available yet. |

---

## Preview

```text
vinyfire> search "Random Access Memories" --artist "Daft Punk" --type album
vinyfire> filter --strict-artist "Daft Punk"
vinyfire> config set download_directory ~/Music
vinyfire> config list
```

---

## Quick Start

### Install from source *(recommended during development)*

```bash
git clone https://github.com/eabc2318/Vinyfire.git
cd Vinyfire

python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### Install with `pipx` *(coming soon)*

```bash
pipx install vinyfire
```

---

## Commands

| Command | Description | Example |
| :--- | :--- | :--- |
| `vinyfire` | Start the interactive terminal session | `vinyfire` |
| `search` | Search tracks or albums | `vinyfire search "Instant Crush" -a "Daft Punk" -l 10` |
| `filter` | Filter current search results | `vinyfire filter --artist "Daft Punk" --strict-title` |
| `config list` | Display all settings | `vinyfire config list` |
| `config get` | Read a single setting | `vinyfire config get download_directory` |
| `config set` | Update a setting in `config.json` | `vinyfire config set file_format m4a` |
| `config reset` | Reset one setting or all settings | `vinyfire config reset file_format` |

> Currently, only the **`m4a`** audio format is supported for downloads.
> See [docs/commands.md](docs/commands.md) for the full CLI reference.

---

## Architecture

Vinyfire is designed around a clean, decoupled **8-module architecture** coordinated by a central orchestrator (`main.py`):

```mermaid
flowchart TD
    User([User]) --> CLI["CLI Interface (cli.py)"]
    CLI <--> Command["Command Parser (command.py)"]
    Command <--> Main["Orchestrator (main.py)"]

    subgraph Modules["Core Modules"]
        Search["Search Engine"]
        Downloader["Downloader"]
        Library["Library"]
        Player["Player"]
        Config["Config Handler"]
    end

    Main <--> Search
    Main <--> Downloader
    Main <--> Library
    Main <--> Player
    Main <--> Config

    Player -->|"Get track"| Library
    Config -.->|"path, format"| Downloader
    Config -.->|"music path"| Library
```

> Dive deeper into module responsibilities and sequence flows in [docs/conception.md](docs/conception.md).

---

## Roadmap

| Module | Status | Description |
| :--- | :---: | :--- |
| **Config Handler** (`config.py`) | ✅ Done | Persistent JSON configuration (`download_directory`, `file_format`, `theme`) |
| **Search Engine** (`search_engine/`) | 🔄 In Progress | Song & album lookup with flexible filtering |
| **Downloader** (`downloader.py`) | 🔄 In Progress | Parallel track & album downloads with cover art |
| **Command Parser** (`command.py`) | 🔄 In Progress | CLI subcommand parsing & validation |
| **Orchestrator & CLI** (`main.py`, `cli.py`) | 🔄 In Progress | Interactive shell & application coordinator |
| **Local Library** (`library.py`) | 📋 Planned | Scan, index, and manage downloaded tracks |
| **Audio Player** (`player.py`) | 📋 Planned | Terminal playback powered by `library.py` |

---

## Development & Quality

Every pull request is automatically checked by GitHub Actions (**lint**, **formatting**, **tests**, **build**, and **API docs**).

<details>
<summary><strong>Developer commands (tests, lint, docs, build)</strong></summary>

```bash
# Run test suite with coverage
pytest --cov=vinyfire

# Check linting & formatting
ruff check .
ruff format --check .

# Auto-format code
ruff format .

# Generate HTML API documentation
pdoc src/vinyfire -o docs/api

# Build wheel & source distribution
python -m build
```

</details>

---

## Documentation

- [Design & Architecture](docs/conception.md) — module architecture, Mermaid diagrams, and MVP backlog
- [CLI Commands](docs/commands.md) — subcommands, flags, and usage examples
- [Config Module](docs/config.md) — configuration schema and API
- [CI/CD Pipeline](docs/ci-cd.md) — automated testing, linting, docs, and release workflows
- [Dependencies & Tooling](docs/dependencies.md) — runtime libraries and dev stack

---

## License

Distributed under the [GNU General Public License v3.0 (GPL-3.0)](LICENSE).
