"""Unit tests for vinyfire.command."""

import pytest

from vinyfire.command import parse_command


def test_parse_config_set() -> None:
    """Config set parses command, action, key, and value (including multi-word paths)."""
    args = parse_command(["config", "set", "file_format", "flac"])
    args_path = parse_command(["config", "set", "download_directory", "/tmp/My", "Music"])

    assert args.command == "config"
    assert args.action == "set"
    assert args.key == "file_format"
    assert args.value == "flac"
    assert args_path.value == "/tmp/My Music"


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


def test_parse_search_defaults_and_unquoted_words() -> None:
    """Search parses quoted or unquoted multi-word titles with defaults."""
    args = parse_command(["search", "Poison Tree"])
    args_unquoted = parse_command(["search", "Poison", "Tree", "-a", "Liz", "Harris"])

    assert args.command == "search"
    assert args.title == "Poison Tree"
    assert args.artist == ""
    assert args.type == "track"
    assert args.limit == 10
    assert args_unquoted.title == "Poison Tree"
    assert args_unquoted.artist == "Liz Harris"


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


def test_parse_search_invalid_limit_exits() -> None:
    """Out-of-range search limits are rejected by argparse."""
    with pytest.raises(SystemExit):
        parse_command(["search", "Poison Tree", "--limit", "0"])
    with pytest.raises(SystemExit):
        parse_command(["search", "Poison Tree", "--limit", "101"])


def test_parse_filter_options() -> None:
    """Filter parses title, artist, strict matching, and reset flags."""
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
    reset_args = parse_command(["filter", "--reset"])

    assert args.command == "filter"
    assert args.title == "Poison Tree"
    assert args.artist == "Grouper"
    assert args.strict_title is True
    assert args.strict_artist is True
    assert args.reset is False
    assert reset_args.reset is True


def test_parse_download_single_range_and_multi() -> None:
    """Download parses a single number, a range, or space-separated tokens."""
    args_single = parse_command(["download", "3"])
    args_range = parse_command(["download", "1-10"])
    args_multi = parse_command(["download", "1", "3", "5"])

    assert args_single.command == "download"
    assert args_single.selection == "3"
    assert args_range.command == "download"
    assert args_range.selection == "1-10"
    assert args_multi.selection == "1 3 5"


def test_parse_unknown_command_exits() -> None:
    """Unknown commands trigger argparse exit."""
    with pytest.raises(SystemExit):
        parse_command(["unknown"])
