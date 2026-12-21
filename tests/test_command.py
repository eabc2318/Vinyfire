"""Unit tests for vinyfire.command."""

import pytest

from vinyfire.command import parse_command


def test_parse_config_set() -> None:
    """Config set parses command, action, key, and value."""
    args = parse_command(["config", "set", "file_format", "flac"])

    assert args.command == "config"
    assert args.action == "set"
    assert args.key == "file_format"
    assert args.value == "flac"


def test_parse_config_get() -> None:
    """Config get parses the requested key."""
    args = parse_command(["config", "get", "file_format"])

    assert args.command == "config"
    assert args.action == "get"
    assert args.key == "file_format"


def test_parse_config_list() -> None:
    """Config list parses without extra arguments."""
    args = parse_command(["config", "list"])

    assert args.command == "config"
    assert args.action == "list"


def test_parse_config_reset_optional_key() -> None:
    """Config reset accepts an optional key argument."""
    args_all = parse_command(["config", "reset"])
    args_one = parse_command(["config", "reset", "theme"])

    assert args_all.command == "config"
    assert args_all.action == "reset"
    assert args_all.key is None
    assert args_one.key == "theme"


def test_parse_search_defaults() -> None:
    """Search parses a title with default artist, type, and limit."""
    args = parse_command(["search", "Poison Tree"])

    assert args.command == "search"
    assert args.title == "Poison Tree"
    assert args.artist == ""
    assert args.type == "track"
    assert args.limit == 10


def test_parse_search_with_options() -> None:
    """Search parses artist, type, and limit options."""
    args = parse_command(
        [
            "search",
            "Poison Tree",
            "--artist",
            "Grouper",
            "--type",
            "track",
            "--limit",
            "5",
        ]
    )

    assert args.command == "search"
    assert args.title == "Poison Tree"
    assert args.artist == "Grouper"
    assert args.type == "track"
    assert args.limit == 5


def test_parse_filter_options() -> None:
    """Filter parses title, artist, and strict matching flags."""
    args = parse_command(
        [
            "filter",
            "--title",
            "Poison Tree",
            "--artist",
            "Grouper",
            "--strict-title",
            "--strict-artist",
        ]
    )

    assert args.command == "filter"
    assert args.title == "Poison Tree"
    assert args.artist == "Grouper"
    assert args.strict_title is True
    assert args.strict_artist is True


def test_parse_unknown_command_exits() -> None:
    """Unknown commands trigger argparse exit."""
    with pytest.raises(SystemExit):
        parse_command(["unknown"])
