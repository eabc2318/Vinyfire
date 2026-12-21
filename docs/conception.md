# Design — Vinyfire

## 1. Project Overview

**Vinyfire** is a command-line interface (CLI) application written in **Python** that lets users search for, download, organize, and play music (songs, albums, and artists) directly from the terminal.

---

## 2. High-Level Architecture

The application follows a modular architecture split into 8 components:

```mermaid
flowchart TD
    User([User]) --> CLI["CLI Interface (cli.py)"]
    CLI <--> Command["Command Parser (command.py)"]
    Command <--> Main["Orchestrator (main.py)"]

    subgraph Modules["Core Modules"]
        Search["Search Engine (search_engine.py)"]
        Downloader["Downloader (downloader.py)"]
        Library["Library (library.py)"]
        Player["Player (player.py)"]
        Config["Config Handler (config.py)"]
    end

    Main <--> Search
    Main <--> Downloader
    Main <--> Library
    Main <--> Player
    Main <--> Config

    subgraph Storage["External & Local Storage"]
        API[(Download API)]
        FS[(Download Directory)]
        ConfigFile[(config.json)]
    end

    Config <-->|"Read / Write"| ConfigFile
    Config -.->|"path, format"| Downloader
    Config -.->|"music path"| Library

    Player -->|"Get track"| Library

    Downloader -->|"Download"| API
    Downloader -->|"Write"| FS
    Library -->|"Scan / Read"| FS
    Player -->|"Play"| FS
```

---

## 3. Module Breakdown

### 3.1. CLI Interface (`cli.py`)
- **Role**: Handles all user interaction in the terminal.
- **Responsibilities**:
  - Read raw input / arguments from the terminal.
  - Pass raw input to the command handler (`command.py`).
  - Display results, progress, and feedback in the terminal.

### 3.2. Command Handler (`command.py`)
- **Role**: Parses, validates, and routes CLI commands.
- **Responsibilities**:
  - Parse subcommands and options (`config`, `search`, `download`, `library`, `play`, etc.).
  - Validate user parameters before passing them on.
  - Call the appropriate orchestration function in `main.py` and return the result to `cli.py`.

### 3.3. Orchestrator (`main.py`)
- **Role**: Central coordinator of the application, decoupled from terminal parsing.
- **Responsibilities**:
  - Orchestrate the workflow between `search_engine.py`, `downloader.py`, `config.py`, `library.py`, and `player.py`.
  - Receive clean Python parameters from `command.py` and return structured results/status.

### 3.4. Search Engine (`search_engine.py`)
- **Role**: Look up the music requested by the user.
- **Responsibilities**:
  - Take search parameters from the orchestrator.
  - Search for **songs**, **albums**, or **artists**.
  - Return the metadata / parameters required by the `downloader` module.

### 3.5. Downloader (`downloader.py`)
- **Role**: Download audio files to the user's machine.
- **Responsibilities**:
  - Receive download parameters from `main.py` (originating from `search_engine.py`).
  - Call the remote API to download the track(s).
  - Request configuration info (such as the download directory path and file format) from the `Config Handler` to save files to the right location.

### 3.6. Config Handler (`config.py`)
- **Role**: Manage persistent Vinyfire settings in a **JSON** file. It does **not** perform any downloads — it only reads, updates, resets, and provides configuration info to other modules (such as `downloader.py` and `library.py`).
- **MVP Features**:
  - Read and edit the JSON configuration file (`config.json`).
  - `get` / `get_all` / `set` / `reset` / `save` methods.
- **Managed Settings**:
  - Download directory path (`download_directory`).
  - Audio file format (`file_format`).
  - CLI theme (`theme`).

### 3.7. Library (`library.py`)
- **Role**: Browse, index, and manage locally downloaded music.
- **Responsibilities**:
  - Read `download_directory` from `config.json` (via `Config Handler`) to locate the user's music files.
  - Scan, search, and list available songs, albums, and artists in the local directory.
  - Provide resolved track paths and metadata to `main.py` and `player.py`.

### 3.8. Player (`player.py`)
- **Role**: Play local audio files from the terminal.
- **Responsibilities**:
  - Use `library.py` to look up and resolve track paths (avoiding duplicate directory/file lookup logic).
  - Handle audio playback controls (play, pause, stop, next/previous, queue).

---

## 4. Main Execution Flow

```mermaid
sequenceDiagram
    actor User as User
    participant CLI as CLI (cli.py)
    participant Cmd as Command Handler (command.py)
    participant Main as Orchestrator (main.py)
    participant Search as Search Engine
    participant Config as Config Handler
    participant DL as Downloader

    User->>CLI: Command (e.g., vinyfire download "artist / song")
    CLI->>Cmd: Forward raw command / arguments
    Cmd->>Cmd: Parse & validate command
    Cmd->>Main: Call corresponding handler
    Main->>Search: Look up song / album / artist
    Search-->>Main: Results (metadata / parameters)
    Main->>DL: Trigger download with search parameters
    DL->>Config: Request download directory path & file format
    Config-->>DL: Configuration values (from config.json)
    DL->>DL: Call API & save audio file
    DL-->>Main: Download status
    Main-->>Cmd: Result summary
    Cmd-->>CLI: Formatted response
    CLI-->>User: Terminal confirmation
```

---

## 5. Target Project Structure

```text
vinyfire/
├── .github/
│   └── workflows/
├── docs/
│   ├── ci-cd.md
│   ├── conception.md
│   ├── config.md
│   └── dependencies.md
├── src/
│   └── vinyfire/
│       ├── __init__.py
│       ├── cli.py             # CLI interface
│       ├── command.py         # Command Handler
│       ├── main.py            # Orchestrator
│       ├── config.py          # Config Handler
│       ├── search_engine.py   # Search Engine
│       ├── downloader.py      # Downloader
│       ├── library.py         # Local Music Library
│       └── player.py          # Audio Player
├── tests/
├── pyproject.toml
└── README.md
```

---

## 6. MVP Backlog

| Module | Status | Core Goal |
| :--- | :--- | :--- |
| Config Handler (`config.py`) | Done | Manage `config.json` (`get`, `get_all`, `set`, `reset`, `save`) and provide settings to other modules |
| Downloader (`downloader.py`) | Todo | Call the download API using parameters from `search_engine.py` and config info from `config.py` |
| Search Engine (`search_engine.py`) | In Progress | Take parameters from the orchestrator and look up songs, albums, or artists |
| Library (`library.py`) | Todo | Scan, list, and manage downloaded tracks using `download_directory` from `config.json` |
| Player (`player.py`) | Todo | Play local audio files using tracks resolved by `library.py` |
| Orchestrator (`main.py`) | Todo | Orchestrate the whole application outside of `cli.py` and `command.py` |
| Command Handler (`command.py`) | Todo | Parse, validate, and dispatch CLI commands to `main.py` |
| CLI Interface (`cli.py`) | Todo | Handle terminal input and output |
