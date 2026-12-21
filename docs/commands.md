# CLI Commands — Vinyfire

Reference of all commands currently supported by `src/vinyfire/command.py`.

---

## 1. `config` — Manage Configuration

Reads, updates, and resets persistent settings stored in `~/.config/vinyfire/config.json`.

| Command | Description |
| :--- | :--- |
| `vinyfire config list` | Show all configuration settings |
| `vinyfire config get <key>` | Show the value of a single setting |
| `vinyfire config set <key> <value>` | Update or add a setting and save it |
| `vinyfire config reset` | Reset all settings to defaults |
| `vinyfire config reset <key>` | Reset a single setting to its default value |

### Examples

```bash
vinyfire config list
vinyfire config get file_format
vinyfire config set file_format flac
vinyfire config reset file_format
vinyfire config reset
```

---

## 2. `search` — Search Music

Searches for songs or albums.

```bash
vinyfire search <title> [options]
```

| Argument / Option | Default | Description |
| :--- | :--- | :--- |
| `title` | *(required)* | Title to search for |
| `-a`, `--artist <name>` | `""` | Optional artist name to narrow the search |
| `-t`, `--type {track,album}` | `track` | Type of result to search for |
| `-l`, `--limit <n>` | `10` | Maximum number of results to return |

### Examples

```bash
vinyfire search "Poison Tree"
vinyfire search "Poison Tree" --artist "Grouper" --type track --limit 5
```

---

## 3. `filter` — Filter Search Results

Filters results after a search.

```bash
vinyfire filter [options]
```

| Option | Default | Description |
| :--- | :--- | :--- |
| `--title <text>` | `None` | Filter results by title |
| `--artist <text>` | `None` | Filter results by artist |
| `--strict-title` | `False` | Keep only results whose title matches exactly |
| `--strict-artist` | `False` | Keep only results whose artist matches exactly |

### Examples

```bash
vinyfire filter --artist "Grouper"
vinyfire filter --title "Poison Tree" --strict-title
vinyfire filter --title "Poison Tree" --artist "Grouper" --strict-title --strict-artist
```
