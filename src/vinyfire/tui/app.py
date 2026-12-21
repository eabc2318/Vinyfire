"""Minimal terminal-style Textual TUI for Vinyfire."""

from __future__ import annotations

import argparse
import contextlib
import io
import shlex
import threading
from typing import Any

from rich.console import RenderableType
from rich.markup import escape
from rich.text import Text
from textual import events, work
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal
from textual.widgets import Input, RichLog, Static

from vinyfire.command import parse_command
from vinyfire.main import VinyfireApp, format_results_columns

BANNER = r"""
 __     ___             __ _
 \ \   / (_)_ __  _   _/ _(_)_ __ ___
  \ \ / /| | '_ \| | | | |_| | '__/ _ \
   \ V / | | | | | |_| |  _| | | |  __/
    \_/  |_|_| |_|\__, |_| |_|_|  \___|
                  |___/
"""

HELP_TEXT = (
    "[bold #ffff00]Commands:[/]\n"
    "  [#00ff5f]search[/] <title> [-a ARTIST] [-t track|album] [-l 1..100]\n"
    "  [#00ff5f]filter[/] [--title TEXT] [--artist NAME] "
    "[--strict-title] [--strict-artist] [--reset]\n"
    "  [#00ff5f]download[/] <selection>   (e.g. download 1, download 1-5, download 1,3,5)\n"
    "  [#00ff5f]config[/] list | get <key> | set <key> <value> | reset [key]\n"
    "  [#ffff00]help[/]   Show this help (or '<cmd> --help')\n"
    "  [#ffff00]clear[/]  Clear terminal output (Ctrl+L)\n"
    "  [#ff55cc]exit[/]   Quit Vinyfire (Ctrl+D)"
)


class VinyfireTUI(App[None]):
    """Pure terminal-style interface with ASCII banner and bottom prompt."""

    CSS_PATH = "styles.tcss"
    TITLE = "Vinyfire"

    BINDINGS = [
        Binding("ctrl+l", "clear_log", "Clear", show=False),
        Binding("ctrl+d", "quit", "Quit", show=False),
        Binding("pageup", "scroll_log_up", "Scroll Up", show=False),
        Binding("pagedown", "scroll_log_down", "Scroll Down", show=False),
    ]

    def __init__(self, app: VinyfireApp | None = None) -> None:
        """Initialize the terminal UI with a shared ``VinyfireApp`` instance."""
        super().__init__()
        self.vinyfire = app or VinyfireApp()
        self._results: list[Any] = []
        self._history: list[str] = []
        self._history_index: int = 0
        self._draft_input: str = ""
        self._worker_lock = threading.Lock()

    def compose(self) -> ComposeResult:
        """Build the layout: ASCII logo on top, output in middle, prompt at bottom."""
        yield Static(BANNER.strip("\n"), id="banner")
        yield RichLog(id="log", markup=True, wrap=True, auto_scroll=True)
        with Horizontal(id="prompt-bar"):
            yield Static("vinyfire> ", id="prompt-prefix")
            yield Input(placeholder="type a command...", id="command-input")

    def on_mount(self) -> None:
        """Focus the command input and show the startup command hint."""
        self._append_output(
            "[bold #ffff00]Type a command:[/] "
            "[#00ff5f]search[/], [#00ff5f]filter[/], "
            "[#00ff5f]download[/], [#00ff5f]config[/], "
            "[#ffff00]help[/], [#ffff00]clear[/], [#ff55cc]exit[/]"
        )
        self.query_one("#command-input", Input).focus()

    def _append_output(self, content: RenderableType) -> None:
        """Append a Rich renderable or safe markup string to the scrollable log."""
        self.query_one("#log", RichLog).write(content)

    def action_clear_log(self) -> None:
        """Clear the output log area."""
        self.query_one("#log", RichLog).clear()

    def action_scroll_log_up(self) -> None:
        """Scroll the output log one page up."""
        self.query_one("#log", RichLog).scroll_page_up(animate=False)

    def action_scroll_log_down(self) -> None:
        """Scroll the output log one page down."""
        self.query_one("#log", RichLog).scroll_page_down(animate=False)

    def on_key(self, event: events.Key) -> None:
        """Handle up/down command history and Ctrl+C behavior."""
        input_widget = self.query_one("#command-input", Input)

        if event.key == "ctrl+c":
            event.prevent_default()
            if input_widget.value:
                input_widget.value = ""
            else:
                self.exit()
            return

        if event.key == "up" and self._history:
            event.prevent_default()
            if self._history_index == len(self._history):
                self._draft_input = input_widget.value
            if self._history_index > 0:
                self._history_index -= 1
                input_widget.value = self._history[self._history_index]
                input_widget.cursor_position = len(input_widget.value)
            return

        if event.key == "down" and self._history:
            event.prevent_default()
            if self._history_index < len(self._history) - 1:
                self._history_index += 1
                input_widget.value = self._history[self._history_index]
            elif self._history_index == len(self._history) - 1:
                self._history_index = len(self._history)
                input_widget.value = self._draft_input
            input_widget.cursor_position = len(input_widget.value)
            return

        if not input_widget.has_focus and event.is_printable:
            input_widget.focus()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Parse and dispatch commands typed at the bottom prompt."""
        raw = event.value.strip()
        event.input.value = ""
        if not raw:
            return

        if not self._history or self._history[-1] != raw:
            self._history.append(raw)
        self._history_index = len(self._history)
        self._draft_input = ""

        if raw in {"exit", "quit"}:
            self.exit()
            return

        if raw == "clear":
            self.action_clear_log()
            return

        self._append_output(f"[bold #00ff5f]vinyfire>[/] {escape(raw)}")

        if raw in {"help", "-h", "--help"}:
            self._append_output(HELP_TEXT)
            return

        try:
            argv = shlex.split(raw)
        except ValueError as error:
            self._append_output(f"[bold #ff55cc]Error:[/] {escape(str(error))}")
            return

        if argv and argv[0] == "help":
            if len(argv) == 1:
                self._append_output(HELP_TEXT)
                return
            argv = [*argv[1:], "--help"]

        stdout_buf = io.StringIO()
        stderr_buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(stdout_buf), contextlib.redirect_stderr(stderr_buf):
                parsed_args = parse_command(argv)
        except SystemExit as exit_exc:
            help_out = stdout_buf.getvalue().strip()
            err_out = stderr_buf.getvalue().strip()
            if exit_exc.code == 0 and help_out:
                self._append_output(f"[#ffff00]{escape(help_out)}[/]")
            elif err_out:
                # Strip redundant usage preamble noise while keeping exact argparse error.
                lines = [line for line in err_out.splitlines() if line.strip()]
                summary = lines[-1] if lines else "Invalid command or arguments."
                self._append_output(f"[#ffff00]{escape(summary)}[/]")
            else:
                self._append_output("[#ffff00]Invalid command or arguments.[/]")
            return

        self._execute_in_thread(parsed_args)

    @work(thread=True)
    def _execute_in_thread(self, args: argparse.Namespace) -> None:
        """Run parsed commands in a background thread so SyncCatalogue and downloads work."""
        with self._worker_lock:
            try:
                self._run_parsed_command(args, threaded=True)
            except Exception as error:
                self.call_from_thread(
                    self._append_output,
                    f"[bold #ff55cc]Error:[/] {escape(str(error))}",
                )

    def _get_col_width(self) -> int:
        """Compute an adaptive column width for 3-column result rendering."""
        try:
            width = max(self.size.width - 6, 72)
        except Exception:
            width = 108
        return max(width // 3, 28)

    def _run_parsed_command(self, args: argparse.Namespace, threaded: bool = False) -> None:
        """Execute an already-parsed Vinyfire command and display the result."""

        def emit(content: RenderableType) -> None:
            if threaded:
                self.call_from_thread(self._append_output, content)
            else:
                self._append_output(content)

        if args.command == "config":
            out = self.vinyfire.handle_config(
                action=args.action,
                key=getattr(args, "key", None),
                value=getattr(args, "value", None),
            )
            emit(f"[#ffff00]{escape(out)}[/]")
            return

        if args.command == "search":
            emit(f"[#ffff00]Searching for {escape(args.title)!r}...[/]")
            self._results = self.vinyfire.handle_search(
                title=args.title,
                artist=args.artist,
                search_type=args.type,
                limit=args.limit,
            )
            ansi_table = format_results_columns(self._results, col_width=self._get_col_width())
            emit(Text.from_ansi(ansi_table))
            return

        if args.command == "filter":
            self._results = self.vinyfire.handle_filter(
                title=args.title,
                artist=args.artist,
                strict_title=args.strict_title,
                strict_artist=args.strict_artist,
                reset_filters=getattr(args, "reset", False),
            )
            ansi_table = format_results_columns(self._results, col_width=self._get_col_width())
            emit(Text.from_ansi(ansi_table))
            return

        if args.command == "download":
            target_dir = str(self.vinyfire.config.get("download_directory"))
            emit(
                f"[#ffff00]Downloading selection {escape(args.selection)!r} "
                f"to {escape(target_dir)}...[/]"
            )
            with (
                contextlib.redirect_stdout(io.StringIO()),
                contextlib.redirect_stderr(io.StringIO()),
            ):
                items = self.vinyfire.handle_download(args.selection, wait=True)

            failed = self.vinyfire.last_download_failures
            succeeded = len(items) - len(failed)
            if succeeded > 0:
                emit(
                    f"[bold #00ff5f]Downloaded {succeeded}/{len(items)} item(s) "
                    f"to {escape(target_dir)}.[/]"
                )
            if failed:
                names = ", ".join(name for name, _ in failed)
                emit(f"[bold #ff55cc]Failed ({len(failed)}):[/] {escape(names)}")
