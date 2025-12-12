"""CLI entry point using Typer."""

import logging
from typing import Optional

import typer
from rich.console import Console
from rich.logging import RichHandler

from agent.cli.run import run_command
from agent.cli.serve import serve_command
from agent.cli.skill import skill_app

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True, show_path=False)],
)

console = Console()

app = typer.Typer(
    name="agent",
    help="AI Agent CLI with extensible skill system",
    no_args_is_help=True,
    rich_markup_mode="rich",
)

# Add subcommands
app.command("run")(run_command)
app.command("serve")(serve_command)
app.add_typer(skill_app, name="skill")


@app.command("tui")
def tui_command():
    """Launch the Textual TUI interface."""
    try:
        from agent.tui.app import AgentApp

        agent_app = AgentApp()
        agent_app.run()
    except ImportError as e:
        console.print(f"[red]TUI not available: {e}[/red]")
        console.print("Install with: pip install textual")
        raise typer.Exit(1)


@app.command("version")
def version_command():
    """Show version information."""
    from agent import __version__

    console.print(f"Agent CLI v{__version__}")


@app.callback()
def main_callback(
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable verbose output"),
    quiet: bool = typer.Option(False, "--quiet", "-q", help="Suppress non-essential output"),
):
    """AI Agent CLI with extensible skill system.

    Use natural language to interact with AI, or invoke skills directly.
    """
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    elif quiet:
        logging.getLogger().setLevel(logging.WARNING)


def main():
    """Entry point."""
    app()


if __name__ == "__main__":
    main()
