"""Integration tests for the Textual terminal UI."""

from __future__ import annotations

import asyncio
from pathlib import Path
from types import SimpleNamespace

from textual.widgets import Input

from vinyfire.main import VinyfireApp
from vinyfire.tui.app import VinyfireTUI


def test_tui_help_brackets_history_and_commands(tmp_path: Path) -> None:
    """TUI handles help, bracketed titles without MarkupError, config, and history."""

    async def _exercise() -> None:
        vinyfire_app = VinyfireApp(config_path=tmp_path / "config.json")
        vinyfire_app.last_results = [
            SimpleNamespace(name="No Surprises [Remastered]", artists="Radiohead"),
            SimpleNamespace(name="Poison Tree [Live]", artists="Grouper"),
        ]
        vinyfire_app._has_searched = True

        tui = VinyfireTUI(app=vinyfire_app)
        async with tui.run_test() as pilot:
            input_widget = tui.query_one("#command-input", Input)
            assert input_widget.has_focus

            # 1. Built-in help and subcommand --help
            input_widget.value = "help"
            await pilot.press("enter")
            input_widget.value = "search --help"
            await pilot.press("enter")

            # 2. Input containing Rich-like brackets [/] must not raise MarkupError
            input_widget.value = "filter --title [Remastered]"
            await pilot.press("enter")
            await asyncio.sleep(0.1)

            assert len(vinyfire_app.last_results) == 1
            assert vinyfire_app.last_results[0].name == "No Surprises [Remastered]"

            # 3. Up-arrow recalls previous command from history
            await pilot.press("up")
            assert input_widget.value == "filter --title [Remastered]"

    asyncio.run(_exercise())
