"""Unit tests for vinyfire.config."""

from pathlib import Path

import pytest


from vinyfire.config import DEFAULT_CONFIG, ConfigHandler


def test_creates_default_config_when_missing(tmp_path: Path) -> None:
    """Creating a handler without an existing file writes defaults to disk."""
    config_file = tmp_path / "nested" / "config.json"

    handler = ConfigHandler(config_path=config_file)

    assert config_file.exists()
    assert handler.get_all() == DEFAULT_CONFIG


def test_get_returns_default_for_missing_key(tmp_path: Path) -> None:
    """get() returns the provided default when the key is absent."""
    handler = ConfigHandler(config_path=tmp_path / "config.json")

    assert handler.get("unknown_key") is None
    assert handler.get("unknown_key", "fallback") == "fallback"


def test_set_updates_and_persists_value(tmp_path: Path) -> None:
    """set() writes both existing and new properties to the JSON file."""
    config_file = tmp_path / "config.json"
    handler = ConfigHandler(config_path=config_file)

    handler.set("file_format", "flac")
    handler.set("max_results", 10)

    reloaded = ConfigHandler(config_path=config_file)
    assert reloaded.get("file_format") == "flac"
    assert reloaded.get("max_results") == 10


def test_reset_single_key_restores_default(tmp_path: Path) -> None:
    """reset(key) restores a single property to its default value on disk."""
    config_file = tmp_path / "config.json"
    handler = ConfigHandler(config_path=config_file)
    handler.set("file_format", "flac")
    handler.set("theme", "dark")

    handler.reset("file_format")

    reloaded = ConfigHandler(config_path=config_file)
    assert reloaded.get("file_format") == DEFAULT_CONFIG["file_format"]
    assert reloaded.get("theme") == "dark"


def test_reset_all_restores_defaults(tmp_path: Path) -> None:
    """reset() without arguments restores the whole config to defaults."""
    config_file = tmp_path / "config.json"
    handler = ConfigHandler(config_path=config_file)
    handler.set("file_format", "flac")
    handler.set("extra", "value")

    handler.reset()

    reloaded = ConfigHandler(config_path=config_file)
    assert reloaded.get_all() == DEFAULT_CONFIG


def test_reset_unknown_key_raises_key_error(tmp_path: Path) -> None:
    """reset(key) raises KeyError when the key is not in DEFAULT_CONFIG."""
    handler = ConfigHandler(config_path=tmp_path / "config.json")

    with pytest.raises(KeyError, match="unknown_key"):
        handler.reset("unknown_key")


def test_invalid_json_root_raises_value_error(tmp_path: Path) -> None:
    """Loading a JSON file whose root is not an object raises ValueError."""
    config_file = tmp_path / "config.json"
    config_file.write_text('["not", "a", "dict"]', encoding="utf-8")

    with pytest.raises(ValueError, match="JSON object"):
        ConfigHandler(config_path=config_file)
