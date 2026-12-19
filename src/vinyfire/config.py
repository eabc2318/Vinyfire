"""Configuration management module for Vinyfire."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DEFAULT_CONFIG_PATH = Path.home() / ".config" / "vinyfire" / "config.json"

DEFAULT_CONFIG: dict[str, Any] = {
    "download_directory": str(Path.home() / "Music" / "Vinyfire"),
    "file_format": "mp3",
    "theme": "default",
}


class ConfigHandler:
    """Manage persistent Vinyfire settings stored in a JSON file."""

    def __init__(self, config_path: Path | None = None) -> None:
        """Initialize the handler and load or create the config file.

        Args:
            config_path: Optional custom path to the JSON config file.
                Defaults to ``~/.config/vinyfire/config.json``.
        """
        self.config_path = Path(config_path) if config_path is not None else DEFAULT_CONFIG_PATH
        self.data: dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        """Load configuration from disk, or create defaults if missing."""
        if not self.config_path.exists():
            self.data = DEFAULT_CONFIG.copy()
            self.save()
            return

        with self.config_path.open("r", encoding="utf-8") as file:
            loaded = json.load(file)

        if not isinstance(loaded, dict):
            raise ValueError("Configuration file must contain a JSON object.")

        self.data = loaded

    def get(self, key: str, default: Any = None) -> Any:
        """Return the value for a configuration key.

        Args:
            key: Name of the configuration property.
            default: Value returned if the key does not exist.

        Returns:
            The stored value, or ``default`` if missing.
        """
        return self.data.get(key, default)

    def get_all(self) -> dict[str, Any]:
        """Return a shallow copy of all configuration settings.

        Returns:
            Dictionary containing all stored configuration properties.
        """
        return self.data.copy()

    def set(self, key: str, value: Any) -> None:
        """Add or update a configuration property and save it to disk.

        Args:
            key: Name of the configuration property.
            value: New JSON-serializable value to store.
        """
        self.data[key] = value
        self.save()

    def reset(self, key: str | None = None) -> None:
        """Reset a configuration property or the whole config to default values.

        Args:
            key: Optional name of the default property to reset. If ``None``,
                resets all properties to ``DEFAULT_CONFIG``.

        Raises:
            KeyError: If ``key`` is provided but does not exist in ``DEFAULT_CONFIG``.
        """
        if key is None:
            self.data = DEFAULT_CONFIG.copy()
        else:
            if key not in DEFAULT_CONFIG:
                raise KeyError(f"Unknown default configuration key: {key!r}")
            self.data[key] = DEFAULT_CONFIG[key]
        self.save()

    def save(self) -> None:
        """Write the current configuration dictionary to the JSON file."""
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with self.config_path.open("w", encoding="utf-8") as file:
            json.dump(self.data, file, indent=4)
