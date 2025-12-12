"""Image preview widget for displaying generated images."""

from pathlib import Path

from textual.widgets import Static


class ImagePreview(Static):
    """Widget to preview generated images.

    Note: Terminal image display is limited. This shows metadata
    and a link to open the image. For full image preview, use
    a terminal with image support (kitty, iTerm2) or open externally.
    """

    DEFAULT_CSS = """
    ImagePreview {
        margin: 1 0;
        padding: 1;
        background: $surface;
        border: round $success;
    }

    ImagePreview.not-found {
        border: round $error;
        background: $error-darken-3;
    }
    """

    def __init__(self, image_path: str | Path):
        super().__init__()
        self.image_path = Path(image_path)

    def on_mount(self) -> None:
        """Handle widget mount."""
        if self.image_path.exists():
            info = self._get_image_info()
            content = f"[bold green]Image:[/bold green] {self.image_path.name}\n{info}"
            self.update(content)
        else:
            self.add_class("not-found")
            self.update(f"[bold red]Image not found:[/bold red] {self.image_path}")

    def _get_image_info(self) -> str:
        """Get image dimensions and size."""
        try:
            from PIL import Image

            with Image.open(self.image_path) as img:
                width, height = img.size
                size_kb = self.image_path.stat().st_size / 1024
                return f"Size: {width}x{height}, {size_kb:.1f} KB, Format: {img.format}"
        except ImportError:
            size_kb = self.image_path.stat().st_size / 1024
            return f"Size: {size_kb:.1f} KB"
        except Exception as e:
            return f"(Could not read image: {e})"
