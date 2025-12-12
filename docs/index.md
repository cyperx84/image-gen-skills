# Agent Documentation

Welcome to the Agent documentation. Agent is a Python CLI/TUI application that wraps the DeepSeek API with an extensible skill system, designed to be usable by both humans and other AI agents.

## What is Agent?

Agent provides multiple interfaces for interacting with DeepSeek AI:

- **CLI** - Command-line interface for quick interactions
- **TUI** - Terminal user interface with streaming chat
- **HTTP API** - REST endpoints and WebSocket for programmatic access

The skill system allows you to extend Agent with custom capabilities like image generation, web scraping, database queries, and more.

## Quick Start

```bash
# Install
git clone <repo>
cd agent
uv venv && uv pip install -e ".[dev]"

# Set API keys
export AGENT_DEEPSEEK_API_KEY=$(gopass show apis/DEEPSEEK_API_KEY)
export GEMINI_API_KEY=$(gopass show apis/GEMINI_API_KEY)  # For imagegen skill

# Try it out
uv run agent skill list
uv run agent run "Hello, what can you do?"
uv run agent tui
```

## Features

### For Humans

- **Natural Language Interface**: Just describe what you want
- **Streaming Responses**: See responses as they're generated
- **Rich TUI**: Full terminal interface with chat history
- **Skill Browser**: Explore and invoke skills directly

### For AI Agents

- **HTTP API**: RESTful endpoints with SSE streaming
- **WebSocket**: Real-time bidirectional communication
- **Direct Invocation**: Call skill tools without LLM overhead
- **Structured Responses**: Consistent JSON response format

### Extensibility

- **Skill System**: Add capabilities via Python packages
- **Directory Loading**: Drop skills in `./skills/` or `~/.agent/skills/`
- **Entry Points**: Register skills via `pyproject.toml`
- **MCP Compatible**: Tools follow MCP-style patterns

## Documentation Overview

| Section | Description |
|---------|-------------|
| [Installation](installation.md) | Setup and configuration |
| [CLI Reference](cli.md) | Command-line usage |
| [TUI Guide](tui.md) | Terminal interface |
| [HTTP API](api.md) | REST and WebSocket API |
| [Skills Overview](skills/overview.md) | Understanding skills |
| [Creating Skills](skills/creating.md) | Build your own skills |
| [ImageGen Skill](skills/imagegen.md) | Image generation |
| [Agent Integration](agents/integration.md) | Agent-to-agent communication |
| [Architecture](architecture.md) | System design |

## Example Use Cases

### Generate Images

```bash
# Via CLI
agent skill run imagegen generate_image -p "a sunset over mountains"

# Via natural language
agent run "Generate an image of a cyberpunk city at night"
```

### Use from Another Agent

```python
import httpx

async with httpx.AsyncClient() as client:
    # Direct skill invocation
    response = await client.post(
        "http://localhost:8080/skills/imagegen/invoke",
        json={"tool": "generate_image", "args": {"prompt": "sunset"}}
    )
    result = response.json()
```

### Build Custom Skills

```python
from agent.skills.base import BaseSkill, tool_schema

class WeatherSkill(BaseSkill):
    @property
    def name(self):
        return "weather"

    def get_tools(self):
        return [self.get_forecast]

    @tool_schema(city={"type": "string", "required": True})
    async def get_forecast(self, args):
        city = args["city"]
        # ... fetch weather ...
        return {"content": [{"type": "text", "text": f"Weather in {city}: Sunny"}]}
```

## Requirements

- Python 3.11+
- DeepSeek API key
- Optional: Gemini API key (for image generation)

## Getting Help

- Check the documentation sections above
- Review example code in the repository
- Open an issue on GitHub

## Next Steps

1. [Install Agent](installation.md)
2. [Learn the CLI](cli.md)
3. [Explore Skills](skills/overview.md)
4. [Build Your Own Skill](skills/creating.md)
