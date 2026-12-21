"""Orchestrator module for Vinyfire."""

from __future__ import annotations

import json
import re
import threading
from collections.abc import Sequence
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from vinyfire.command import parse_command
from vinyfire.config import ConfigHandler
from vinyfire.downloader import AlbumDownloader, TrackDownloader
from vinyfire.search_engine.fetchers import fetchSpotifyAlbumsInfo, fetchSpotifyMusicsInfo
from vinyfire.search_engine.filters import SearchFilter, StrictTitleFilter

YELLOW = "\033[93m"
PINK = "\033[95m"
GREEN = "\033[92m"
RESET = "\033[0m"


def extract_artist_names(item: Any) -> list[str]:
    """Extract credited artist names from a Spotify entity or test object.

    Args:
        item: Spotify ``Track``/``Album`` instance or a custom object with ``artists``.

    Returns:
        List of non-empty artist name strings.
    """
    artists_attr = getattr(item, "artists", None)
    if artists_attr is None:
        return []

    if isinstance(artists_attr, str):
        cleaned = artists_attr.strip()
        return [cleaned] if cleaned else []

    items = getattr(artists_attr, "items", None)
    if items is not None:
        names: list[str] = []
        for artist_item in items:
            profile = getattr(artist_item, "profile", None)
            name = getattr(profile, "name", None) if profile is not None else None
            if isinstance(name, str) and name.strip():
                names.append(name.strip())
        return names

    if isinstance(artists_attr, Sequence):
        return [str(entry).strip() for entry in artists_attr if str(entry).strip()]

    return []


def format_artist_display(item: Any) -> str:
    """Return a comma-separated artist display string for a result item.

    Args:
        item: Result object from search or filter.

    Returns:
        Joined artist names, or an empty string if unavailable.
    """
    return ", ".join(extract_artist_names(item))


def format_results_columns(results: Sequence[Any], columns: int = 3, col_width: int = 36) -> str:
    """Format search or filter results into aligned terminal columns.

    Args:
        results: Sequence of result objects or strings.
        columns: Number of columns per row.
        col_width: Character width allocated to each column.

    Returns:
        Multi-line ANSI-colored string.
    """
    if not results:
        return f"{YELLOW}No results found.{RESET}"

    lines: list[str] = []
    for start in range(0, len(results), columns):
        row_items = results[start : start + columns]
        cells: list[str] = []
        for offset, item in enumerate(row_items):
            index = start + offset + 1
            raw_name = str(getattr(item, "name", item))
            artist_display = format_artist_display(item)
            full_text = f"{raw_name} — {artist_display}" if artist_display else raw_name
            label = f"{index}. {full_text}"
            if len(label) > col_width - 2:
                label = label[: col_width - 5] + "..."
            color = (GREEN, YELLOW, PINK)[(index - 1) % 3]
            cells.append(f"{color}{label.ljust(col_width)}{RESET}")
        lines.append("".join(cells).rstrip())
    return "\n".join(lines)


def parse_selection(selection: str, max_index: int) -> list[int]:
    """Parse 1-based result number(s) or range(s) into unique 0-based indices.

    Supports single numbers (``"3"``), inclusive ranges (``"1-10"``), and
    comma- or space-separated combinations (``"1, 3, 5-7"``).

    Args:
        selection: Selection string provided by the user.
        max_index: Total number of available results.

    Returns:
        List of unique 0-based indices in selection order.

    Raises:
        ValueError: If the selection syntax is invalid or out of bounds.
    """
    if max_index < 1:
        raise ValueError("No results available to select from.")

    text = selection.strip()
    if not text:
        raise ValueError("Selection cannot be empty.")

    tokens = [tok for tok in re.split(r"[\s,]+", text) if tok]
    if not tokens:
        raise ValueError("Selection cannot be empty.")

    indices: list[int] = []
    seen: set[int] = set()

    for token in tokens:
        if "-" in token:
            parts = token.split("-", maxsplit=1)
            if len(parts) != 2 or not parts[0].isdigit() or not parts[1].isdigit():
                raise ValueError(f"Invalid range format: {token!r}. Use e.g. '1-10'.")
            start, end = int(parts[0]), int(parts[1])
            if start < 1 or end < start or end > max_index:
                raise ValueError(f"Range {token!r} is out of bounds (1-{max_index}).")
            for idx in range(start - 1, end):
                if idx not in seen:
                    seen.add(idx)
                    indices.append(idx)
        else:
            if not token.isdigit():
                raise ValueError(
                    f"Invalid selection: {token!r}. Use a number or range like '1-10'."
                )
            number = int(token)
            if number < 1 or number > max_index:
                raise ValueError(f"Selection {number} is out of bounds (1-{max_index}).")
            idx = number - 1
            if idx not in seen:
                seen.add(idx)
                indices.append(idx)

    return indices


def _adapt_item_for_downloader(item: Any, search_type: str) -> Any:
    """Adapt a search result so ``TrackDownloader`` receives string artist metadata.

    ``TrackDownloader`` passes ``item.artists`` directly into a YouTube search
    query string, while ``spotapi.Track.artists`` is an ``Artists`` container.

    Args:
        item: Raw Spotify track or album result.
        search_type: ``"track"`` or ``"album"``.

    Returns:
        Object compatible with ``TrackDownloader`` or ``AlbumDownloader``.
    """
    if search_type == "album" or isinstance(getattr(item, "artists", None), str):
        return item

    return SimpleNamespace(
        id=getattr(item, "id", ""),
        name=getattr(item, "name", str(item)),
        uri=getattr(item, "uri", ""),
        artists=format_artist_display(item),
    )


class VinyfireApp:
    """Coordinate commands, configuration, search, filtering, and downloads."""

    def __init__(self, config_path: Path | None = None) -> None:
        """Initialize the application orchestrator.

        Args:
            config_path: Optional custom path to the JSON config file.
        """
        self.config = ConfigHandler(config_path=config_path)
        self.last_results: list[Any] = []
        self._unfiltered_results: list[Any] = []
        self.last_search_type: str = "track"
        self._has_searched: bool = False
        self.last_download_failures: list[tuple[str, str]] = []

    def handle_config(
        self,
        action: str,
        key: str | None = None,
        value: str | None = None,
    ) -> str:
        """Execute a configuration action.

        Args:
            action: Action to run (``list``, ``get``, ``set``, or ``reset``).
            key: Configuration property name, when required.
            value: New property value for ``set``.

        Returns:
            Formatted text describing the result.
        """
        if action == "list":
            return json.dumps(self.config.get_all(), indent=4)

        if action == "get" and key is not None:
            result = self.config.get(key)
            return f"{key} = {result}" if result is not None else f"Key not found: {key}"

        if action == "set" and key is not None and value is not None:
            if key == "download_directory":
                value = str(Path(value).expanduser())
            self.config.set(key, value)
            return f"Updated {key} = {value}"

        if action == "reset":
            self.config.reset(key)
            if key is None:
                return "Configuration reset to defaults."
            return f"Reset {key} = {self.config.get(key)}"

        raise ValueError(f"Unsupported config action: {action!r}")

    def handle_search(
        self,
        title: str,
        artist: str = "",
        search_type: str = "track",
        limit: int = 10,
    ) -> list[Any]:
        """Run a music search and store the results in memory.

        Args:
            title: Title to search for.
            artist: Optional artist name.
            search_type: Either ``track`` or ``album``.
            limit: Maximum number of results requested (1-100).

        Returns:
            List of search results stored in ``self.last_results``.
        """
        cleaned_title = title.strip()
        if not cleaned_title:
            raise ValueError("Search title cannot be empty.")
        if limit < 1:
            raise ValueError("Limit must be at least 1.")

        if search_type == "album":
            results = fetchSpotifyAlbumsInfo(cleaned_title, artist.strip(), limit=limit)
        else:
            results = fetchSpotifyMusicsInfo(cleaned_title, artist.strip(), limit=limit)

        limited = list(results)[:limit]
        self.last_results = limited
        self._unfiltered_results = list(limited)
        self.last_search_type = search_type
        self._has_searched = True
        return self.last_results

    def handle_filter(
        self,
        title: str | None = None,
        artist: str | None = None,
        strict_title: bool = False,
        strict_artist: bool = False,
        reset_filters: bool = False,
    ) -> list[Any]:
        """Filter the last stored search results.

        Args:
            title: Optional title filter value.
            artist: Optional artist filter value.
            strict_title: If ``True``, keep only exact title matches.
            strict_artist: If ``True``, keep only exact artist matches.
            reset_filters: If ``True``, restore the unfiltered search results.

        Returns:
            Filtered list of results.
        """
        if not self._has_searched and not self.last_results:
            raise ValueError("No search results available. Run 'search' first.")

        if reset_filters:
            if self._unfiltered_results:
                self.last_results = list(self._unfiltered_results)
            return self.last_results

        if strict_title and title is None:
            raise ValueError("--strict-title requires --title.")
        if strict_artist and artist is None:
            raise ValueError("--strict-artist requires --artist.")
        if title is None and artist is None:
            raise ValueError("Provide at least one filter option (--title, --artist, or --reset).")

        if not self._has_searched and not self.last_results:
            raise ValueError("No search results available. Run 'search' first.")

        if reset_filters:
            if self._unfiltered_results:
                self.last_results = list(self._unfiltered_results)
            return self.last_results

        if strict_title and title is None:
            raise ValueError("--strict-title requires --title.")
        if strict_artist and artist is None:
            raise ValueError("--strict-artist requires --artist.")
        if title is None and artist is None:
            raise ValueError("Provide at least one filter option (--title, --artist, or --reset).")

        results = list(self.last_results)

        if title is not None:
            if strict_title:
                results = StrictTitleFilter(title, results)
            else:
                needle = title.lower()
                results = SearchFilter(
                    lambda item: needle in str(getattr(item, "name", "")).lower(),
                    results,
                )

        if artist is not None:
            if strict_artist:
                results = SearchFilter(
                    lambda item: (
                        artist in extract_artist_names(item)
                        or format_artist_display(item) == artist
                    ),
                    results,
                )
            else:
                needle = artist.lower()
                results = SearchFilter(
                    lambda item: any(needle in name.lower() for name in extract_artist_names(item)),
                    results,
                )

        self.last_results = results
        return self.last_results

    def handle_download(self, selection: str, wait: bool = True) -> list[Any]:
        """Download selected items from the last search or filter results.

        Args:
            selection: 1-based number(s) or range(s) (e.g. ``"3"``, ``"1-10"``).
            wait: If ``True``, wait for spawned download threads to complete so
                failures are recorded in ``self.last_download_failures``.

        Returns:
            List of items queued/completed for download.
        """
        if not self.last_results:
            raise ValueError("No search results available. Run 'search' first.")

        indices = parse_selection(selection, len(self.last_results))
        raw_dir = self.config.get("download_directory") or str(Path.home() / "Music" / "Vinyfire")
        download_path = Path(str(raw_dir)).expanduser()
        download_path.mkdir(parents=True, exist_ok=True)
        download_dir = str(download_path)

        selected_items = [self.last_results[idx] for idx in indices]
        downloader_cls = AlbumDownloader if self.last_search_type == "album" else TrackDownloader

        self.last_download_failures = []
        downloaders = []
        spawned_threads: list[threading.Thread] = []

        for item in selected_items:
            adapted = _adapt_item_for_downloader(item, self.last_search_type)
            before = set(threading.enumerate())
            downloader = downloader_cls(adapted, download_dir)
            downloader.download()
            after = set(threading.enumerate())
            spawned_threads.extend(after - before)
            downloaders.append((item, downloader))

        if wait:
            for thread in spawned_threads:
                if thread is not threading.current_thread():
                    thread.join()

            for item, downloader in downloaders:
                if downloader.failed:
                    item_name = str(getattr(item, "name", item))
                    item_artist = format_artist_display(item)
                    self.last_download_failures.append((item_name, item_artist))

        return selected_items

    def run(self, argv: Sequence[str] | None = None) -> int:
        """Parse and execute a single CLI command.

        Args:
            argv: Optional list of CLI arguments. Defaults to ``sys.argv[1:]``.

        Returns:
            Exit status code (``0`` on success, ``1`` on failure).
        """
        args = parse_command(argv)

        if args.command == "config":
            print(
                self.handle_config(
                    action=args.action,
                    key=getattr(args, "key", None),
                    value=getattr(args, "value", None),
                )
            )
            return 0

        if args.command == "search":
            results = self.handle_search(
                title=args.title,
                artist=args.artist,
                search_type=args.type,
                limit=args.limit,
            )
            print(format_results_columns(results))
            return 0

        if args.command == "filter":
            results = self.handle_filter(
                title=args.title,
                artist=args.artist,
                strict_title=args.strict_title,
                strict_artist=args.strict_artist,
                reset_filters=getattr(args, "reset", False),
            )
            print(format_results_columns(results))
            return 0

        if args.command == "download":
            items = self.handle_download(args.selection, wait=True)
            failed_count = len(self.last_download_failures)
            succeeded = len(items) - failed_count
            target_dir = self.config.get("download_directory")
            if succeeded > 0:
                print(f"{GREEN}Downloaded {succeeded}/{len(items)} item(s) to {target_dir}.{RESET}")
            if failed_count > 0:
                print(f"{PINK}Failed to download {failed_count} item(s).{RESET}")
                return 1
            return 0

        return 1


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point for running the Vinyfire orchestrator.

    Args:
        argv: Optional list of CLI arguments. Defaults to ``sys.argv[1:]``.

    Returns:
        Exit status code (``0`` on success).
    """
    app = VinyfireApp()
    return app.run(argv)


if __name__ == "__main__":
    raise SystemExit(main())
