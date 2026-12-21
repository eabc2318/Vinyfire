"""CLI entry point for Vinyfire using Rich and the Textual TUI."""

from __future__ import annotations

import sys
from collections.abc import Sequence

from rich.console import Console
from rich.markup import escape

from vinyfire.main import VinyfireApp

err_console = Console(stderr=True)


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point for the Vinyfire command-line interface.

    Runs a single command when arguments are provided, or launches the
    interactive Textual TUI when invoked with no arguments.

    Args:
        argv: Optional list of CLI arguments. Defaults to ``sys.argv[1:]``.

    Returns:
        Exit status code (``0`` on success, non-zero on error).
    """
    app = VinyfireApp()
    arguments = list(sys.argv[1:] if argv is None else argv)

    if not arguments:
        from vinyfire.tui import VinyfireTUI

        VinyfireTUI(app=app).run()
        return 0

    try:
        return app.run(arguments)
    except SystemExit as exit_exc:
        return int(exit_exc.code) if isinstance(exit_exc.code, int) else 0
    except Exception as error:
        err_console.print(f"[bold #ff55cc]Error:[/bold #ff55cc] {escape(str(error))}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
