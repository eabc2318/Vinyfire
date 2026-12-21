"""Command parser module for Vinyfire."""

from __future__ import annotations

import argparse
from collections.abc import Sequence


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
    set_parser.add_argument("value", help="New value to store.")

    reset_parser = config_actions.add_parser("reset", help="Reset configuration to defaults.")
    reset_parser.add_argument("key", nargs="?", default=None, help="Optional property to reset.")

    search_parser = subparsers.add_parser("search", help="Search for songs or albums.")
    search_parser.add_argument("title", help="Title to search for.")
    search_parser.add_argument(
        "-a",
        "--artist",
        default="",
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
        type=int,
        default=10,
        help="Maximum number of results to return (default: 10).",
    )

    filter_parser = subparsers.add_parser("filter", help="Filter the current search results.")
    filter_parser.add_argument(
        "--title",
        default=None,
        help="Filter results by title.",
    )
    filter_parser.add_argument(
        "--artist",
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

    return parser


def parse_command(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments into a structured namespace.

    Args:
        argv: Optional list of command-line arguments. Defaults to ``sys.argv[1:]``.

    Returns:
        Parsed ``argparse.Namespace`` containing the command and its parameters.
    """
    parser = build_parser()
    return parser.parse_args(argv)
