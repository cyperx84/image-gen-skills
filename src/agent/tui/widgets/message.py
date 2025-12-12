"""Message widgets for chat display."""

from textual.widgets import Markdown, Static


class UserMessage(Static):
    """Widget for displaying user messages."""

    DEFAULT_CSS = """
    UserMessage {
        margin-bottom: 1;
        padding: 1;
        background: $primary-darken-2;
        border: round $primary;
    }
    """

    def __init__(self, content: str):
        super().__init__(content, classes="message user-message")


class AssistantMessage(Static):
    """Widget for displaying assistant messages with streaming support."""

    DEFAULT_CSS = """
    AssistantMessage {
        margin-bottom: 1;
        padding: 1;
        background: $surface;
        border: round $secondary;
    }

    AssistantMessage.error {
        background: $error-darken-2;
        border: round $error;
    }
    """

    def __init__(self):
        super().__init__("...", classes="message assistant-message")
        self._content = ""

    def update_content(self, content: str, is_error: bool = False) -> None:
        """Update the message content.

        Args:
            content: New content to display
            is_error: Whether this is an error message
        """
        self._content = content
        self.update(content)

        if is_error:
            self.add_class("error")
        else:
            self.remove_class("error")

    @property
    def content(self) -> str:
        """Get the current content."""
        return self._content
