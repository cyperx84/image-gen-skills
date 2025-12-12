# TUI Guide

The Terminal User Interface (TUI) provides a rich, interactive experience for chatting with the agent.

## Launching the TUI

```bash
agent tui
```

## Interface Overview

```
┌─────────────────────────────────────────────────────────────────┐
│ Agent - AI Assistant with Skills                    │ Ctrl+C Quit │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ Welcome! Type a message or use Ctrl+S to browse skills. │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ Generate an image of a sunset                           │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ I'll generate an image of a sunset for you...           │   │
│  │                                                         │   │
│  │ [Tool: mcp__imagegen__generate_image]                   │   │
│  │ Generated image: ./attachments/sunset.png               │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│ Type your message... (Ctrl+S for skills)                        │
├─────────────────────────────────────────────────────────────────┤
│ Ctrl+C Quit │ Ctrl+S Skills │ Ctrl+N New Chat                   │
└─────────────────────────────────────────────────────────────────┘
```

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Enter` | Send message |
| `Ctrl+C` | Quit application |
| `Ctrl+S` | Open skills browser |
| `Ctrl+N` | Start new conversation |
| `Ctrl+P` | Open command palette |
| `Escape` | Go back / close overlay |
| `↑` / `↓` | Scroll messages |
| `Page Up` / `Page Down` | Scroll faster |

## Screens

### Chat Screen

The main screen for conversing with the agent.

**Features:**
- Streaming responses (see text appear as it's generated)
- Message history with user/assistant distinction
- System messages for status updates
- Auto-scroll to latest message

**Tips:**
- Messages are styled differently for user (blue) and assistant (gray)
- Tool calls are shown inline in the response
- Long responses can be scrolled

### Skills Browser

Access via `Ctrl+S` to browse and learn about available skills.

```
┌─────────────────────────────────┬───────────────────────────────────┐
│ Available Skills                │ imagegen v1.0.0                   │
├─────────────────────────────────┤                                   │
│ Name      │ Description │ Tools │ Generate and edit images from     │
├───────────┼─────────────┼───────┤ text prompts using Google Gemini. │
│ imagegen  │ Generate... │ 3     │                                   │
│           │             │       │ Tools:                            │
│           │             │       │                                   │
│           │             │       │ generate_image                    │
│           │             │       │   Generate an image from a text   │
│           │             │       │   prompt.                         │
│           │             │       │     - prompt*: string             │
│           │             │       │     - provider: string            │
│           │             │       │     - aspect_ratio: string        │
│           │             │       │                                   │
│           │             │       │ edit_image                        │
│           │             │       │   Edit an existing image with...  │
│           │             │       │                                   │
├───────────┴─────────────┴───────┤                                   │
│ [Back (Esc)]                    │                                   │
└─────────────────────────────────┴───────────────────────────────────┘
```

**Navigation:**
- Use arrow keys to select a skill
- Press `Enter` to view skill details
- Press `Escape` to return to chat

## Using the Chat

### Basic Conversation

1. Type your message in the input field
2. Press `Enter` to send
3. Watch the response stream in

### Working with Skills

You can use natural language to invoke skills:

```
You: Generate an image of a cyberpunk city at night with neon lights

Agent: I'll generate that image for you...
       [Tool: mcp__imagegen__generate_image]
       Generated image: ./attachments/20240115_cyberpunk_city.png
       Markdown: ![cyberpunk city](./attachments/20240115_cyberpunk_city.png)
```

### Multi-turn Conversations

The TUI maintains conversation history, so you can have follow-up questions:

```
You: Generate a sunset image

Agent: [generates sunset.png]

You: Now make it more dramatic with storm clouds

Agent: I'll edit the image to add storm clouds...
       [Tool: mcp__imagegen__edit_image]
```

### Starting Fresh

Press `Ctrl+N` to clear the conversation and start fresh.

## Image Preview

When images are generated, the TUI shows a preview widget with:
- Filename
- Image dimensions
- File size

Note: Full image display depends on terminal support. For best results:
- Use a terminal with image support (kitty, iTerm2, WezTerm)
- Or open the image file directly

## Customization

### Terminal Requirements

For the best experience:
- Use a terminal that supports 256 colors or true color
- Enable Unicode support
- Minimum 80x24 terminal size recommended

### Themes

The TUI uses Textual's default theme. Future versions may support custom themes via CSS.

## Troubleshooting

### "TUI not available"

Install Textual:

```bash
pip install textual
```

### Colors look wrong

Ensure your terminal supports 256 colors:

```bash
echo $TERM
# Should show something like xterm-256color
```

### Text is garbled

Check Unicode support:

```bash
echo "Unicode: ✓ ✗ → ←"
```

If symbols don't display correctly, configure your terminal for UTF-8.

### Slow performance

- Reduce terminal window size
- Disable transparency in terminal
- Use a hardware-accelerated terminal

## Alternative: CLI for Quick Tasks

For quick one-off tasks, the CLI might be faster:

```bash
# Quick query
agent run "Generate a sunset image"

# Direct skill invocation
agent skill run imagegen generate_image -p "sunset"
```

Use the TUI when you want:
- Multi-turn conversations
- To browse skills
- A persistent interface

## Next Steps

- [CLI Reference](cli.md) - Command-line interface
- [HTTP API](api.md) - Programmatic access
- [Creating Skills](skills/creating.md) - Build custom skills
