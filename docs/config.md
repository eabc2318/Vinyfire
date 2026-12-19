# Config Module — Vinyfire

## How `config.py` Works

`src/vinyfire/config.py` defines `ConfigHandler`, which manages persistent Vinyfire settings in `~/.config/vinyfire/config.json`.

- **Default values (`DEFAULT_CONFIG`)**: `download_directory` (`~/Music/Vinyfire`), `file_format` (`"mp3"`), and `theme` (`"default"`).
- **`get(key, default=None)`**: reads a setting without modifying the file.
- **`get_all()`**: returns a copy of all settings.
- **`set(key, value)`**: updates or adds a setting and immediately saves it to disk.
- **`reset(key=None)`**: restores a single key (or the entire config if no key is given) to its default value and saves.
- **`save()`**: writes the current settings dictionary to `config.json` (creates parent folders automatically).

---

## Manual Test (Without Touching Your Real Config)

### 1. Activate the virtual environment and open Python

```bash
source .venv/bin/activate
python3
```

### 2. Try `ConfigHandler` in the Python console (`>>>`)

```python
from pathlib import Path
from vinyfire.config import ConfigHandler

# Use a temporary file so ~/.config/vinyfire/config.json stays untouched
c = ConfigHandler(Path("/tmp/test_vinyfire.json"))

print(c.get_all())               # Show default settings
c.set("file_format", "flac")     # Update and save
print(c.get("file_format"))      # -> "flac"
c.reset("file_format")           # Restore default ("mp3")
print(c.get_all())               # Verify the final config
exit()
```

### 3. Inspect the generated JSON file

```bash
cat /tmp/test_vinyfire.json
```

---

## Automated Tests

```bash
pytest --cov=vinyfire
```
