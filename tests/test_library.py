"""Unit tests for vinyfire.Library."""

from pathlib import Path

import pytest

from vinyfire.config import ConfigHandler
from vinyfire.Library import Library


def _config(tmp_path: Path, download_directory: Path) -> ConfigHandler:
    config = ConfigHandler(tmp_path / "config.json")
    config.set("download_directory", str(download_directory))
    return config


def test_loads_audio_files_recursively_in_order(tmp_path: Path) -> None:
    """The library lists supported audio files and ignores non-audio files."""
    music_directory = tmp_path / "music"
    nested_directory = music_directory / "album"
    nested_directory.mkdir(parents=True)
    (music_directory / "z-song.MP3").touch()
    (nested_directory / "a-song.m4a").touch()
    (nested_directory / "cover.jpg").touch()
    (music_directory / "notes.txt").touch()

    library = Library(_config(tmp_path, music_directory))

    assert library.tracks == [
        nested_directory / "a-song.m4a",
        music_directory / "z-song.MP3",
    ]


def test_missing_download_directory_has_no_tracks(tmp_path: Path) -> None:
    """A download directory that has not been created yet produces an empty library."""
    library = Library(_config(tmp_path, tmp_path / "not-created"))

    assert library.tracks == []


def test_rejects_non_directory_download_path(tmp_path: Path) -> None:
    """An existing file cannot be used as the music directory."""
    file_path = tmp_path / "not-a-directory"
    file_path.touch()

    with pytest.raises(NotADirectoryError):
        Library(_config(tmp_path, file_path))
