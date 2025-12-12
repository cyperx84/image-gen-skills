"""Serve command - HTTP API server."""

from typing import Optional

import typer
from rich.console import Console

from agent.core.config import AgentConfig

console = Console()


def serve_command(
    host: Optional[str] = typer.Option(None, "--host", "-h", help="Host to bind to"),
    port: Optional[int] = typer.Option(None, "--port", "-p", help="Port to bind to"),
    reload: bool = typer.Option(False, "--reload", help="Enable auto-reload for development"),
):
    """Start the HTTP API server.

    The server provides REST endpoints for agent interaction:
        - POST /query: Natural language query with streaming response
        - GET /skills: List available skills
        - POST /skills/{name}/invoke: Direct skill invocation
        - WebSocket /ws: Real-time streaming

    Examples:
        agent serve
        agent serve --port 8000
        agent serve --host 0.0.0.0 --port 8080
    """
    try:
        import uvicorn
    except ImportError:
        console.print("[red]uvicorn not installed. Install with: pip install uvicorn[/red]")
        raise typer.Exit(1)

    config = AgentConfig.load()
    bind_host = host or config.api_host
    bind_port = port or config.api_port

    console.print(f"[green]Starting Agent API server...[/green]")
    console.print(f"  Host: {bind_host}")
    console.print(f"  Port: {bind_port}")
    console.print(f"  Docs: http://{bind_host}:{bind_port}/docs")
    console.print()

    uvicorn.run(
        "agent.api.app:app",
        host=bind_host,
        port=bind_port,
        reload=reload,
        log_level="info",
    )
