"""Main Textual TUI Application."""

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.widgets import Footer, Header

from agent.tui.screens.chat import ChatScreen
from agent.tui.screens.skills import SkillsScreen


class AgentApp(App):
    """Main Textual TUI Application for Agent.

    Features:
        - Streaming chat interface
        - Skill browser
        - Command palette
        - Image preview (for generated images)
    """

    TITLE = "Agent"
    SUB_TITLE = "AI Assistant with Skills"
    CSS_PATH = "styles/app.tcss"

    BINDINGS = [
        Binding("ctrl+c", "quit", "Quit", show=True),
        Binding("ctrl+s", "show_skills", "Skills", show=True),
        Binding("ctrl+n", "new_conversation", "New Chat", show=True),
        Binding("ctrl+p", "command_palette", "Commands", show=False),
        Binding("escape", "back", "Back", show=False),
    ]

    SCREENS = {
        "chat": ChatScreen,
        "skills": SkillsScreen,
    }

    def compose(self) -> ComposeResult:
        """Compose the application layout."""
        yield Header()
        yield Footer()

    def on_mount(self) -> None:
        """Handle application mount."""
        self.push_screen("chat")

    def action_show_skills(self) -> None:
        """Show skills browser screen."""
        self.push_screen("skills")

    def action_new_conversation(self) -> None:
        """Start a new conversation."""
        chat_screen = self.query_one(ChatScreen, ChatScreen)
        if chat_screen:
            chat_screen.new_conversation()

    def action_back(self) -> None:
        """Go back to previous screen."""
        if len(self.screen_stack) > 1:
            self.pop_screen()
