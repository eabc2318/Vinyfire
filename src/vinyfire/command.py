"""Command parser module for Vinyfire."""

from __future__ import annotations

import argparse
from collections.abc import Sequence


def _positive_limit(raw: str) -> int:
    """Validate that ``--limit`` is an integer between 1 and 100.

    Args:
        raw: Raw CLI string value.

    Returns:
        Validated integer limit.

    Raises:
        argparse.ArgumentTypeError: If ``raw`` is not an integer in ``1..100``.
    """
    try:
        value = int(raw)
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"invalid int value: {raw!r}") from error

    if not 1 <= value <= 100:
        raise argparse.ArgumentTypeError("limit must be between 1 and 100")
    return value


def build_parser() -> argparse.ArgumentParser:
    """Build and return the CLI argument parser.

    Returns:
        Configured ``ArgumentParser`` supporting Vinyfire subcommands.
    """
    parser = argparse.ArgumentParser(
        prog="vinyfire",
        description="Search and download music from the terminal.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    config_parser = subparsers.add_parser("config", help="Manage Vinyfire configuration.")
    config_actions = config_parser.add_subparsers(dest="action", required=True)

    config_actions.add_parser("list", help="Show all configuration settings.")

    get_parser = config_actions.add_parser("get", help="Get a configuration value.")
    get_parser.add_argument("key", help="Configuration property name.")

    set_parser = config_actions.add_parser("set", help="Set a configuration value.")
    set_parser.add_argument("key", help="Configuration property name.")
    set_parser.add_argument("value", nargs="+", help="New value to store.")

    reset_parser = config_actions.add_parser("reset", help="Reset configuration to defaults.")
    reset_parser.add_argument("key", nargs="?", default=None, help="Optional property to reset.")

    search_parser = subparsers.add_parser("search", help="Search for songs or albums.")
    search_parser.add_argument("title", nargs="+", help="Title to search for.")
    search_parser.add_argument(
        "-a",
        "--artist",
        nargs="+",
        default=None,
        help="Optional artist name to narrow the search.",
    )
    search_parser.add_argument(
        "-t",
        "--type",
        choices=["track", "album"],
        default="track",
        help="Type of result to search for (default: track).",
    )
    search_parser.add_argument(
        "-l",
        "--limit",
        type=_positive_limit,
        default=10,
        help="Maximum number of results to return, 1-100 (default: 10).",
    )

    filter_parser = subparsers.add_parser("filter", help="Filter the current search results.")
    filter_parser.add_argument(
        "--title",
        nargs="+",
        default=None,
        help="Filter results by title.",
    )
    filter_parser.add_argument(
        "--artist",
        nargs="+",
        default=None,
        help="Filter results by artist.",
    )
    filter_parser.add_argument(
        "--strict-title",
        action="store_true",
        help="Keep only results whose title matches exactly.",
    )
    filter_parser.add_argument(
        "--strict-artist",
        action="store_true",
        help="Keep only results whose artist matches exactly.",
    )
    filter_parser.add_argument(
        "--reset",
        action="store_true",
        help="Restore unfiltered results from the last search.",
    )

    download_parser = subparsers.add_parser(
        "download",
        help="Download one or more items from the current search results.",
    )
    download_parser.add_argument(
        "selection",
        nargs="+",
        help="Result number(s) or range(s) to download (e.g. '3', '1-10', '1,3,5').",
    )

    return parser


def parse_command(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments into a structured namespace.

    Multi-word token lists (such as unquoted titles or artist names) are
    automatically joined into single strings.

    Args:
        argv: Optional list of command-line arguments. Defaults to ``sys.argv[1:]``.

    Returns:
        Parsed ``argparse.Namespace`` containing the command and its parameters.
    """
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "config" and args.action == "set" and isinstance(args.value, list):
        args.value = " ".join(args.value)

    if args.command == "search":
        if isinstance(args.title, list):
            args.title = " ".join(args.title)
        args.artist = (
            " ".join(args.artist) if isinstance(args.artist, list) else (args.artist or "")
        )

    if args.command == "filter":
        if isinstance(args.title, list):
            args.title = " ".join(args.title)
        if isinstance(args.artist, list):
            args.artist = " ".join(args.artist)

    if args.command == "download" and isinstance(args.selection, list):
        args.selection = " ".join(args.selection)

    return args

    if args.command == "config" and args.action == "set" and isinstance(args.value, list):
        args.value = " ".join(args.value)

    if args.command == "search":
        if isinstance(args.title, list):
            args.title = " ".join(args.title)
        if isinstance(args.artist, list):
            args.artist = " ".join(args.artist)
        else:
            args.artist = args.artist or ""

    if args.command == "filter":
        if isinstance(args.title, list):
            args.title = " ".join(args.title)
        if isinstance(args.artist, list):
            args.artist = " ".join(args.artist)

    if args.command == "download" and isinstance(args.selection, list):
        args.selection = " ".join(args.selection)

    return args
