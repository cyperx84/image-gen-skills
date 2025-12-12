"""Skill management commands."""

import asyncio
import json
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from agent.skills.registry import SkillRegistry

console = Console()

skill_app = typer.Typer(
    name="skill",
    help="Manage and invoke skills",
    no_args_is_help=True,
)


@skill_app.command("list")
def list_skills():
    """List available skills and their tools."""
    registry = SkillRegistry.get_instance()
    registry.load_skills()

    skills = registry.list_skills()

    if not skills:
        console.print("[yellow]No skills found.[/yellow]")
        console.print("\nSkills are loaded from:")
        console.print("  - ~/.agent/skills/")
        console.print("  - ./skills/")
        console.print("  - pyproject.toml entry points")
        return

    table = Table(title="Available Skills", show_header=True)
    table.add_column("Name", style="cyan", no_wrap=True)
    table.add_column("Description")
    table.add_column("Tools", style="green")

    for name in skills:
        skill = registry.get_skill(name)
        tools = ", ".join(t.__name__ for t in skill.get_tools())
        description = skill.metadata.description[:60]
        if len(skill.metadata.description) > 60:
            description += "..."

        table.add_row(name, description, tools)

    console.print(table)


@skill_app.command("info")
def skill_info(
    skill_name: str = typer.Argument(..., help="Skill name"),
):
    """Show detailed information about a skill."""
    registry = SkillRegistry.get_instance()
    registry.load_skills()

    try:
        skill = registry.get_skill(skill_name)
    except KeyError:
        console.print(f"[red]Skill not found: {skill_name}[/red]")
        raise typer.Exit(1)

    console.print(f"[bold cyan]{skill.name}[/bold cyan] v{skill.metadata.version}")
    console.print()
    console.print(skill.metadata.description)
    console.print()

    # Tools table
    tools_table = Table(title="Tools", show_header=True)
    tools_table.add_column("Name", style="green")
    tools_table.add_column("Description")

    for tool_func in skill.get_tools():
        doc = tool_func.__doc__ or ""
        first_line = doc.strip().split("\n")[0] if doc else "No description"
        tools_table.add_row(tool_func.__name__, first_line)

    console.print(tools_table)


@skill_app.command("run")
def run_skill(
    skill_name: str = typer.Argument(..., help="Skill name"),
    tool_name: str = typer.Argument(..., help="Tool name"),
    args_json: Optional[str] = typer.Option(
        None, "--args", "-a", help="Tool arguments as JSON"
    ),
    prompt: Optional[str] = typer.Option(
        None, "--prompt", "-p", help="Prompt argument (shorthand for --args '{\"prompt\": \"...\"}')"
    ),
    output_json: bool = typer.Option(False, "--json", "-j", help="Output as JSON"),
):
    """Directly invoke a skill tool.

    Examples:
        agent skill run imagegen list_providers
        agent skill run imagegen generate_image -p "a sunset over mountains"
        agent skill run imagegen generate_image -a '{"prompt": "sunset", "aspect_ratio": "16:9"}'
    """
    asyncio.run(_run_skill_async(skill_name, tool_name, args_json, prompt, output_json))


async def _run_skill_async(
    skill_name: str,
    tool_name: str,
    args_json: Optional[str],
    prompt: Optional[str],
    output_json: bool,
):
    """Async implementation of skill run."""
    registry = SkillRegistry.get_instance()
    registry.load_skills()

    try:
        skill = registry.get_skill(skill_name)
    except KeyError:
        console.print(f"[red]Skill not found: {skill_name}[/red]")
        raise typer.Exit(1)

    # Parse arguments
    if args_json:
        try:
            args = json.loads(args_json)
        except json.JSONDecodeError as e:
            console.print(f"[red]Invalid JSON: {e}[/red]")
            raise typer.Exit(1)
    elif prompt:
        args = {"prompt": prompt}
    else:
        args = {}

    try:
        result = await skill.invoke_tool(tool_name, args)

        if output_json:
            console.print_json(data=result)
        else:
            # Extract and print text content
            content = result.get("content", [])
            for block in content:
                if block.get("type") == "text":
                    text = block.get("text", "")
                    if result.get("is_error"):
                        console.print(f"[red]{text}[/red]")
                    else:
                        console.print(text)

    except ValueError as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)
    except Exception as e:
        console.print(f"[red]Tool execution failed: {e}[/red]")
        raise typer.Exit(1)


@skill_app.command("tools")
def list_tools(
    skill_name: str = typer.Argument(..., help="Skill name"),
):
    """List tools available in a skill."""
    registry = SkillRegistry.get_instance()
    registry.load_skills()

    try:
        skill = registry.get_skill(skill_name)
    except KeyError:
        console.print(f"[red]Skill not found: {skill_name}[/red]")
        raise typer.Exit(1)

    console.print(f"[bold]Tools in {skill_name}:[/bold]\n")

    for tool_func in skill.get_tools():
        console.print(f"  [cyan]{tool_func.__name__}[/cyan]")

        # Show input schema if available
        schema = getattr(tool_func, "_input_schema", None)
        if schema and schema.get("properties"):
            props = schema["properties"]
            required = schema.get("required", [])

            for prop_name, prop_info in props.items():
                req_marker = "*" if prop_name in required else ""
                prop_type = prop_info.get("type", "any")
                description = prop_info.get("description", "")
                console.print(f"    {prop_name}{req_marker}: {prop_type}")
                if description:
                    console.print(f"      [dim]{description}[/dim]")

        console.print()
