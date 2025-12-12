"""Run command - natural language agent interaction."""

import asyncio
from typing import Optional

import typer
from rich.console import Console
from rich.live import Live
from rich.markdown import Markdown
from rich.panel import Panel

from agent.core.agent import Agent

console = Console()


def run_command(
    prompt: str = typer.Argument(..., help="Natural language prompt for the agent"),
    skills: Optional[list[str]] = typer.Option(
        None, "--skill", "-s", help="Skills to enable (can specify multiple)"
    ),
    no_stream: bool = typer.Option(False, "--no-stream", help="Disable streaming output"),
    system: Optional[str] = typer.Option(
        None, "--system", help="Custom system prompt"
    ),
):
    """Run agent with a natural language prompt.

    Examples:
        agent run "Generate an image of a sunset"
        agent run "List available image providers" -s imagegen
        agent run "What skills do you have?"
    """
    asyncio.run(_run_async(prompt, skills, no_stream, system))


async def _run_async(
    prompt: str,
    skills: Optional[list[str]],
    no_stream: bool,
    system: Optional[str],
):
    """Async implementation of run command."""
    try:
        agent = Agent(skills=skills, system_prompt=system)

        console.print(Panel(prompt, title="[bold blue]You[/bold blue]", border_style="blue"))
        console.print()

        if no_stream:
            # Collect full response
            content = ""
            async for response in agent.query(prompt, stream=True):
                content += response.content

            console.print(
                Panel(
                    Markdown(content),
                    title="[bold green]Agent[/bold green]",
                    border_style="green",
                )
            )
        else:
            # Stream response
            content = ""
            with Live(
                Panel("", title="[bold green]Agent[/bold green]", border_style="green"),
                console=console,
                refresh_per_second=10,
            ) as live:
                async for response in agent.query(prompt, stream=True):
                    content += response.content
                    live.update(
                        Panel(
                            Markdown(content),
                            title="[bold green]Agent[/bold green]",
                            border_style="green",
                        )
                    )

        console.print()

    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted[/yellow]")
        raise typer.Exit(130)
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)
