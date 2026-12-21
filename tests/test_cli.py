"""Unit tests for vinyfire.cli."""

from pathlib import Path

from vinyfire.cli import main


def test_main_runs_single_config_command(monkeypatch, tmp_path: Path, capsys) -> None:
    """Passing arguments runs one command without entering interactive mode."""
    config_file = tmp_path / "config.json"
    monkeypatch.setattr("vinyfire.config.DEFAULT_CONFIG_PATH", config_file)

    exit_code = main(["config", "set", "file_format", "flac"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "file_format = flac" in captured.out
