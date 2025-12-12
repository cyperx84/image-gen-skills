# CLI Reference

The Agent CLI provides command-line access to all agent functionality.

## Basic Usage

```bash
agent [OPTIONS] COMMAND [ARGS]
```

### Global Options

| Option | Description |
|--------|-------------|
| `--verbose, -v` | Enable verbose output (DEBUG logging) |
| `--quiet, -q` | Suppress non-essential output |
| `--help` | Show help message |

## Commands

### `agent run`

Run the agent with a natural language prompt.

```bash
agent run [OPTIONS] PROMPT
```

**Arguments:**
- `PROMPT` - Natural language prompt (required)

**Options:**
| Option | Description |
|--------|-------------|
| `--skill, -s` | Enable specific skills (can use multiple times) |
| `--no-stream` | Disable streaming output |
| `--system` | Custom system prompt |

**Examples:**

```bash
# Basic query
agent run "What can you help me with?"

# With specific skills
agent run "Generate an image of a sunset" -s imagegen

# Multiple skills
agent run "Generate an image and describe it" -s imagegen -s vision

# Non-streaming (wait for complete response)
agent run "Write a haiku" --no-stream

# Custom system prompt
agent run "Hello" --system "You are a pirate. Speak like one."
```

### `agent skill`

Manage and invoke skills.

#### `agent skill list`

List all available skills.

```bash
agent skill list
```

**Output:**
```
┏━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┓
┃ Name       ┃ Description                       ┃ Tools               ┃
┡━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━┩
│ imagegen   │ Generate and edit images from...  │ generate_image, ... │
└────────────┴───────────────────────────────────┴─────────────────────┘
```

#### `agent skill info`

Show detailed information about a skill.

```bash
agent skill info SKILL_NAME
```

**Example:**

```bash
agent skill info imagegen
```

**Output:**
```
imagegen v1.0.0

Generate and edit images from text prompts using Google Gemini...

┏━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Name            ┃ Description                              ┃
┡━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ generate_image  │ Generate an image from a text prompt.    │
│ edit_image      │ Edit an existing image with a text...    │
│ list_providers  │ List available image generation...       │
└─────────────────┴──────────────────────────────────────────┘
```

#### `agent skill tools`

List tools in a skill with parameter details.

```bash
agent skill tools SKILL_NAME
```

**Example:**

```bash
agent skill tools imagegen
```

**Output:**
```
Tools in imagegen:

  generate_image
    prompt*: string
      Text description of the image to generate
    provider: string
      Provider (google, google-pro)
    output_path: string
      Output directory or file path
    aspect_ratio: string
      Aspect ratio (1:1, 16:9, 9:16, etc.)
    resolution: string
      Resolution (1K, 2K, 4K)

  edit_image
    ...
```

#### `agent skill run`

Directly invoke a skill tool.

```bash
agent skill run [OPTIONS] SKILL_NAME TOOL_NAME
```

**Options:**
| Option | Description |
|--------|-------------|
| `--args, -a` | Tool arguments as JSON |
| `--prompt, -p` | Shorthand for `{"prompt": "..."}` |
| `--json, -j` | Output as JSON |

**Examples:**

```bash
# Using --prompt shorthand
agent skill run imagegen generate_image -p "a sunset over mountains"

# Using JSON arguments
agent skill run imagegen generate_image -a '{"prompt": "sunset", "aspect_ratio": "16:9"}'

# List providers (no arguments needed)
agent skill run imagegen list_providers

# Get JSON output
agent skill run imagegen list_providers --json

# Edit an image
agent skill run imagegen edit_image -a '{"prompt": "add a rainbow", "input_images": ["./photo.png"]}'
```

### `agent serve`

Start the HTTP API server.

```bash
agent serve [OPTIONS]
```

**Options:**
| Option | Description |
|--------|-------------|
| `--host, -h` | Host to bind to (default: 127.0.0.1) |
| `--port, -p` | Port to bind to (default: 8080) |
| `--reload` | Enable auto-reload for development |

**Examples:**

```bash
# Default settings
agent serve

# Custom port
agent serve --port 3000

# Expose to network
agent serve --host 0.0.0.0 --port 8080

# Development mode with auto-reload
agent serve --reload
```

**Output:**
```
Starting Agent API server...
  Host: 127.0.0.1
  Port: 8080
  Docs: http://127.0.0.1:8080/docs
```

### `agent tui`

Launch the Textual terminal user interface.

```bash
agent tui
```

See [TUI Guide](tui.md) for details on using the interface.

### `agent version`

Show version information.

```bash
agent version
```

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | General error |
| 2 | API/generation error |
| 130 | Interrupted (Ctrl+C) |

## Environment Variables

The CLI respects these environment variables:

```bash
# Required for agent queries
AGENT_ANTHROPIC_API_KEY=sk-ant-...

# Skill-specific
GEMINI_API_KEY=...

# Server defaults
AGENT_API_HOST=127.0.0.1
AGENT_API_PORT=8080
```

## Shell Completion

### Bash

```bash
# Add to ~/.bashrc
eval "$(_AGENT_COMPLETE=bash_source agent)"
```

### Zsh

```bash
# Add to ~/.zshrc
eval "$(_AGENT_COMPLETE=zsh_source agent)"
```

### Fish

```fish
# Add to ~/.config/fish/completions/agent.fish
_AGENT_COMPLETE=fish_source agent | source
```

## Piping and Scripting

```bash
# Pipe output
agent run "Generate a haiku" | tee output.txt

# Use in scripts
result=$(agent skill run imagegen generate_image -p "sunset" --json)
image_path=$(echo "$result" | jq -r '.result.metadata.image_path')

# Check exit code
if agent skill run imagegen list_providers > /dev/null 2>&1; then
    echo "ImageGen is available"
fi
```

## Common Workflows

### Generate and Open Image

```bash
# Generate image and open it
agent skill run imagegen generate_image -p "a cat" --json | \
    jq -r '.result.metadata.image_path' | \
    xargs open  # macOS
```

### Batch Processing

```bash
# Generate multiple images
for prompt in "sunset" "mountains" "ocean"; do
    agent skill run imagegen generate_image -p "$prompt"
done
```

### Interactive Session

For multi-turn conversations, use the TUI:

```bash
agent tui
```

Or the HTTP API for programmatic access.

## Next Steps

- [TUI Guide](tui.md) - Interactive terminal interface
- [HTTP API](api.md) - REST and WebSocket access
- [Creating Skills](skills/creating.md) - Build custom skills
