"""Skills browser screen."""

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, DataTable, Input, Label, Markdown, Static

from agent.skills.registry import SkillRegistry


class SkillsScreen(Screen):
    """Skills browser screen for viewing and invoking skills."""

    CSS = """
    SkillsScreen {
        layout: horizontal;
    }

    #skills-list {
        width: 40%;
        border-right: solid $surface;
        padding: 1;
    }

    #skill-details {
        width: 60%;
        padding: 1;
    }

    #skills-table {
        height: 1fr;
    }

    #detail-content {
        height: 1fr;
        overflow-y: auto;
    }

    #back-button {
        dock: bottom;
        margin-top: 1;
    }

    .section-title {
        text-style: bold;
        margin-bottom: 1;
    }

    .tool-item {
        margin-bottom: 1;
        padding: 0 1;
    }

    .tool-name {
        text-style: bold;
        color: $success;
    }
    """

    def __init__(self):
        super().__init__()
        self.registry = SkillRegistry.get_instance()
        self.selected_skill: str | None = None

    def compose(self) -> ComposeResult:
        """Compose the skills screen layout."""
        with Horizontal():
            with Vertical(id="skills-list"):
                yield Label("Available Skills", classes="section-title")
                yield DataTable(id="skills-table")
                yield Button("Back (Esc)", id="back-button", variant="primary")

            with Vertical(id="skill-details"):
                yield Label("Select a skill", classes="section-title", id="detail-title")
                yield Vertical(id="detail-content")

    def on_mount(self) -> None:
        """Handle screen mount."""
        self._populate_skills_table()

    def _populate_skills_table(self) -> None:
        """Populate the skills table."""
        table = self.query_one("#skills-table", DataTable)
        table.clear(columns=True)

        table.add_columns("Name", "Description", "Tools")
        table.cursor_type = "row"

        for name in self.registry.list_skills():
            skill = self.registry.get_skill(name)
            desc = skill.metadata.description[:40]
            if len(skill.metadata.description) > 40:
                desc += "..."
            tools = len(skill.get_tools())
            table.add_row(name, desc, str(tools), key=name)

        if not self.registry.list_skills():
            table.add_row("No skills", "Install skills to ./skills/", "-")

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        """Handle skill selection."""
        if event.row_key:
            self.selected_skill = str(event.row_key.value)
            self._show_skill_details(self.selected_skill)

    def _show_skill_details(self, skill_name: str) -> None:
        """Show details for selected skill."""
        try:
            skill = self.registry.get_skill(skill_name)
        except KeyError:
            return

        # Update title
        title = self.query_one("#detail-title", Label)
        title.update(f"{skill.name} v{skill.metadata.version}")

        # Update content
        content = self.query_one("#detail-content", Vertical)
        content.remove_children()

        # Description
        content.mount(Static(skill.metadata.description, classes="skill-description"))
        content.mount(Static(""))

        # Tools section
        content.mount(Label("Tools:", classes="section-title"))

        for tool_func in skill.get_tools():
            tool_name = tool_func.__name__
            doc = tool_func.__doc__ or "No description"
            first_line = doc.strip().split("\n")[0]

            tool_widget = Vertical(classes="tool-item")
            content.mount(tool_widget)
            tool_widget.mount(Static(f"[bold green]{tool_name}[/bold green]"))
            tool_widget.mount(Static(f"  {first_line}"))

            # Show parameters
            schema = getattr(tool_func, "_input_schema", None)
            if schema and schema.get("properties"):
                props = schema["properties"]
                required = schema.get("required", [])

                for prop_name, prop_info in props.items():
                    req = "*" if prop_name in required else ""
                    ptype = prop_info.get("type", "any")
                    tool_widget.mount(
                        Static(f"    - {prop_name}{req}: {ptype}", classes="param")
                    )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button press."""
        if event.button.id == "back-button":
            self.app.pop_screen()
