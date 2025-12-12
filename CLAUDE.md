# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AI Agent CLI/TUI with extensible skill system. Wraps DeepSeek API with streaming support, provides CLI, TUI (Textual), and HTTP API interfaces. Designed to be usable by both humans and other AI agents.

## Development Commands

```bash
# Setup
uv venv && uv pip install -e ".[dev]"

# Run CLI
uv run agent --help
uv run agent run "your prompt here"
uv run agent skill list
uv run agent skill run imagegen generate_image -p "a sunset"

# Start HTTP API server
uv run agent serve --port 8080

# Launch TUI
uv run agent tui

# Linting
uv run ruff check .
uv run ruff format .

# Tests
uv run pytest
```

## Architecture

```
src/agent/
├── core/           # Core agent infrastructure
│   ├── agent.py    # Main Agent class (wraps DeepSeek API)
│   ├── config.py   # AgentConfig (pydantic-settings)
│   └── session.py  # Session/Message for conversation history
├── skills/         # Skill system
│   ├── base.py     # BaseSkill abstract class + @tool_schema decorator
│   ├── schema.py   # SkillMetadata (parses SKILL.md)
│   ├── loader.py   # SkillLoader (directory + entry points)
│   └── registry.py # SkillRegistry singleton
├── cli/            # Typer CLI
│   ├── main.py     # Entry point, subcommands
│   ├── run.py      # `agent run` - natural language
│   ├── skill.py    # `agent skill list/run/info`
│   └── serve.py    # `agent serve` - HTTP API
├── api/            # FastAPI HTTP API
│   ├── app.py      # FastAPI application
│   ├── models.py   # Pydantic request/response models
│   ├── websocket.py # WebSocket endpoint
│   └── routes/     # REST endpoints
└── tui/            # Textual TUI
    ├── app.py      # Main Application
    ├── screens/    # Chat, Skills screens
    └── widgets/    # Message, ImagePreview widgets

skills/imagegen/    # Image generation skill
├── SKILL.md        # Skill metadata
├── skill.py        # ImageGenSkill (BaseSkill impl)
├── config.py       # ImageGenConfig
└── providers/      # Google provider
```

## Key Patterns

### Creating a Skill

```python
from agent.skills.base import BaseSkill, tool_schema

class MySkill(BaseSkill):
    @property
    def name(self) -> str:
        return "myskill"

    def get_tools(self) -> list:
        return [self.my_tool]

    @tool_schema(
        arg1={"type": "string", "description": "...", "required": True},
        arg2={"type": "number", "required": False},
    )
    async def my_tool(self, args: dict) -> dict:
        return {"content": [{"type": "text", "text": "Result"}]}
```

### Skill Loading

Skills are discovered from:
1. `~/.agent/skills/` - User-level skills
2. `./skills/` - Project-level skills
3. `pyproject.toml` entry points (`agent.skills` group)

### HTTP API Endpoints

- `GET /health` - Health check
- `POST /query` - Natural language query (SSE streaming)
- `GET /skills` - List skills
- `POST /skills/{name}/invoke` - Direct tool invocation
- `WebSocket /ws` - Real-time bidirectional

### Environment Variables

- `AGENT_DEEPSEEK_API_KEY` - DeepSeek API key
- `GEMINI_API_KEY` - Google AI Studio key (for imagegen)
- `AGENT_API_HOST` / `AGENT_API_PORT` - Server binding

## Important Implementation Details

- All async operations use `httpx.AsyncClient`
- Agent streams DeepSeek responses via SSE (OpenAI-compatible format)
- Skills return `{"content": [{"type": "text", "text": "..."}]}` format
- TUI uses Textual workers for async streaming
- Config loaded from env vars with `AGENT_` prefix
