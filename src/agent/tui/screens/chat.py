"""Chat screen with streaming responses."""

from textual.app import ComposeResult
from textual.containers import ScrollableContainer, Vertical
from textual.screen import Screen
from textual.widgets import Input, Markdown, Static
from textual.worker import Worker, get_current_worker

from agent.core.agent import Agent
from agent.core.session import Session
from agent.tui.widgets.message import AssistantMessage, UserMessage


class ChatScreen(Screen):
    """Main conversation screen with streaming chat."""

    CSS = """
    ChatScreen {
        layout: vertical;
    }

    #messages-container {
        height: 1fr;
        scrollbar-gutter: stable;
    }

    #messages {
        height: auto;
        padding: 1;
    }

    #input-container {
        height: auto;
        max-height: 5;
        padding: 0 1;
        border-top: solid $primary;
    }

    #prompt-input {
        width: 100%;
    }

    .message {
        margin-bottom: 1;
        padding: 1;
        border: round $surface;
    }

    .user-message {
        background: $primary-darken-2;
        border: round $primary;
    }

    .assistant-message {
        background: $surface;
        border: round $secondary;
    }

    .system-message {
        background: $warning-darken-3;
        text-style: italic;
    }
    """

    def __init__(self):
        super().__init__()
        self.session = Session()
        self.agent = Agent()
        self._current_response: AssistantMessage | None = None
        self._worker: Worker | None = None

    def compose(self) -> ComposeResult:
        """Compose the chat screen layout."""
        with ScrollableContainer(id="messages-container"):
            yield Vertical(id="messages")

        with Vertical(id="input-container"):
            yield Input(
                placeholder="Type your message... (Ctrl+S for skills)",
                id="prompt-input",
            )

    def on_mount(self) -> None:
        """Handle screen mount."""
        self.query_one("#prompt-input", Input).focus()
        self._add_system_message("Welcome! Type a message or use Ctrl+S to browse skills.")

    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle user input submission."""
        prompt = event.value.strip()
        if not prompt:
            return

        # Clear input
        input_widget = self.query_one("#prompt-input", Input)
        input_widget.value = ""

        # Add user message
        self._add_user_message(prompt)

        # Create placeholder for assistant response
        self._current_response = AssistantMessage()
        messages = self.query_one("#messages", Vertical)
        messages.mount(self._current_response)

        # Scroll to bottom
        container = self.query_one("#messages-container", ScrollableContainer)
        container.scroll_end(animate=False)

        # Start streaming worker
        self._worker = self.run_worker(self._stream_response(prompt), exclusive=True)

    async def _stream_response(self, prompt: str) -> None:
        """Worker to stream agent response."""
        worker = get_current_worker()
        content_buffer = ""

        try:
            async for response in self.agent.query(prompt, stream=True):
                if worker.is_cancelled:
                    break

                content_buffer += response.content

                # Update the response widget
                self.call_from_thread(self._update_response, content_buffer)

            # Add to session
            self.session.add_message("assistant", content_buffer)

        except Exception as e:
            self.call_from_thread(
                self._update_response, f"Error: {e}", is_error=True
            )

    def _update_response(self, content: str, is_error: bool = False) -> None:
        """Update the current response widget."""
        if self._current_response:
            self._current_response.update_content(content, is_error)

            # Scroll to bottom
            container = self.query_one("#messages-container", ScrollableContainer)
            container.scroll_end(animate=False)

    def _add_user_message(self, content: str) -> None:
        """Add a user message to the chat."""
        self.session.add_message("user", content)
        messages = self.query_one("#messages", Vertical)
        messages.mount(UserMessage(content))

    def _add_system_message(self, content: str) -> None:
        """Add a system message to the chat."""
        messages = self.query_one("#messages", Vertical)
        msg = Static(content, classes="message system-message")
        messages.mount(msg)

    def new_conversation(self) -> None:
        """Start a new conversation."""
        # Cancel any running worker
        if self._worker and self._worker.is_running:
            self._worker.cancel()

        # Clear session
        self.session = Session()
        self.agent.new_session()
        self._current_response = None

        # Clear messages
        messages = self.query_one("#messages", Vertical)
        messages.remove_children()

        # Add welcome message
        self._add_system_message("New conversation started.")

        # Focus input
        self.query_one("#prompt-input", Input).focus()
