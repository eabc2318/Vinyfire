"""Unit tests for vinyfire.main."""

from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from vinyfire.config import DEFAULT_CONFIG
from vinyfire.main import (
    VinyfireApp,
    extract_artist_names,
    format_results_columns,
    parse_selection,
)


def _make_spotify_track(track_id: str, name: str, artist_names: list[str]) -> SimpleNamespace:
    """Build a mock Spotify Track matching spotapi's nested artists structure."""
    items = [SimpleNamespace(profile=SimpleNamespace(name=artist)) for artist in artist_names]
    return SimpleNamespace(
        id=track_id,
        name=name,
        uri=f"spotify:track:{track_id}",
        artists=SimpleNamespace(items=items),
    )


def test_handle_config_set_get_and_reset(tmp_path: Path) -> None:
    """Config actions update, read, and reset values on disk."""
    app = VinyfireApp(config_path=tmp_path / "config.json")

    assert "file_format = flac" in app.handle_config("set", key="file_format", value="flac")
    assert app.handle_config("get", key="file_format") == "file_format = flac"
    assert app.handle_config("reset", key="file_format") == (
        f"Reset file_format = {DEFAULT_CONFIG['file_format']}"
    )


def test_extract_artist_names_handles_spotify_and_string() -> None:
    """Artist extraction supports spotapi nested objects, strings, and None."""
    spot_track = _make_spotify_track("1", "Poison Tree", ["Grouper", "Liz Harris"])
    simple_track = SimpleNamespace(name="Poison Tree", artists="Grouper")
    empty_track = SimpleNamespace(name="Untitled", artists=None)

    assert extract_artist_names(spot_track) == ["Grouper", "Liz Harris"]
    assert extract_artist_names(simple_track) == ["Grouper"]
    assert extract_artist_names(empty_track) == []


def test_format_results_columns_includes_artist_name() -> None:
    """Formatted columns display both track title and artist name."""
    track = _make_spotify_track("1", "Poison Tree", ["Grouper"])
    rendered = format_results_columns([track])

    assert "Poison Tree — Grouper" in rendered


def test_handle_filter_by_title_and_artist_on_spotify_objects(tmp_path: Path) -> None:
    """Filter works with real spotapi-shaped nested artist structures and --reset."""
    app = VinyfireApp(config_path=tmp_path / "config.json")
    initial = [
        _make_spotify_track("1", "Poison Tree", ["Grouper"]),
        _make_spotify_track("2", "Heavy Water", ["Grouper"]),
        _make_spotify_track("3", "Poison", ["Other Artist"]),
    ]
    app.last_results = list(initial)
    app._unfiltered_results = list(initial)
    app._has_searched = True

    strict = app.handle_filter(
        title="Poison Tree",
        artist="Grouper",
        strict_title=True,
        strict_artist=True,
    )
    assert len(strict) == 1
    assert strict[0].name == "Poison Tree"

    restored = app.handle_filter(reset_filters=True)
    assert len(restored) == 3


def test_handle_filter_validation_errors(tmp_path: Path) -> None:
    """Filter raises clear errors when called before search or with invalid flags."""
    app = VinyfireApp(config_path=tmp_path / "config.json")

    with pytest.raises(ValueError, match="Run 'search' first"):
        app.handle_filter(title="Poison Tree")

    app.last_results = [SimpleNamespace(name="Poison Tree", artists="Grouper")]
    with pytest.raises(ValueError, match="--strict-title requires --title"):
        app.handle_filter(strict_title=True)
    with pytest.raises(ValueError, match="Provide at least one filter option"):
        app.handle_filter()


def test_handle_download_adapts_spotify_track_and_tracks_failures(
    monkeypatch, tmp_path: Path
) -> None:
    """Download converts nested Spotify artists to string for TrackDownloader."""
    captured: list[tuple[Any, str]] = []

    class FakeTrackDownloader:
        def __init__(self, obj: Any, path: str) -> None:
            self.obj = obj
            self.path = path
            self.failed: list[tuple[str, str]] = []
            captured.append((obj, path))

        def download(self) -> None:
            if self.obj.name == "Broken Song":
                self.failed.append((self.obj.name, self.obj.artists))

    monkeypatch.setattr("vinyfire.main.TrackDownloader", FakeTrackDownloader)

    app = VinyfireApp(config_path=tmp_path / "config.json")
    dl_dir = tmp_path / "downloads"
    app.handle_config("set", key="download_directory", value=str(dl_dir))
    app.last_results = [
        _make_spotify_track("1", "Poison Tree", ["Grouper"]),
        _make_spotify_track("2", "Broken Song", ["Grouper"]),
    ]

    items = app.handle_download("1-2", wait=True)

    assert len(items) == 2
    assert captured[0][0].artists == "Grouper"
    assert captured[0][1] == str(dl_dir)
    assert app.last_download_failures == [("Broken Song", "Grouper")]


def test_parse_selection_single_range_and_list() -> None:
    """Parse_selection converts 1-based numbers, ranges, and lists to unique 0-based indices."""
    assert parse_selection("3", max_index=10) == [2]
    assert parse_selection("1-4", max_index=10) == [0, 1, 2, 3]
    assert parse_selection("1, 3, 2-4", max_index=10) == [0, 2, 1, 3]


def test_parse_selection_invalid_raises_value_error() -> None:
    """Invalid or out-of-bounds selections raise ValueError."""
    with pytest.raises(ValueError):
        parse_selection("11", max_index=10)
    with pytest.raises(ValueError):
        parse_selection("5-2", max_index=10)
    with pytest.raises(ValueError):
        parse_selection("abc", max_index=10)
