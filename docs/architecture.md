# Architecture

This document describes the internal architecture of the Agent system.

## High-Level Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                           Interfaces                                │
├─────────────────┬─────────────────┬─────────────────────────────────┤
│       CLI       │       TUI       │           HTTP API              │
│    (Typer)      │   (Textual)     │   (FastAPI + WebSocket)         │
└────────┬────────┴────────┬────────┴────────────────┬────────────────┘
         │                 │                         │
         └─────────────────┼─────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│                         Core Agent                                   │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │                      Agent Class                             │    │
│  │  - Wraps Claude API                                          │    │
│  │  - Manages conversation sessions                             │    │
│  │  - Routes tool calls to skills                               │    │
│  │  - Streams responses                                         │    │
│  └─────────────────────────────────────────────────────────────┘    │
└────────────────────────────────┬────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        Skill System                                  │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                  │
│  │   Loader    │──│  Registry   │──│  BaseSkill  │                  │
│  └─────────────┘  └─────────────┘  └──────┬──────┘                  │
│                                           │                          │
│                          ┌────────────────┼────────────────┐         │
│                          ▼                ▼                ▼         │
│                   ┌──────────┐     ┌──────────┐     ┌──────────┐    │
│                   │ ImageGen │     │  Custom  │     │  Custom  │    │
│                   │  Skill   │     │ Skill A  │     │ Skill B  │    │
│                   └──────────┘     └──────────┘     └──────────┘    │
└─────────────────────────────────────────────────────────────────────┘
```

## Directory Structure

```
src/agent/
├── __init__.py          # Package exports
├── __main__.py          # `python -m agent` support
│
├── core/                # Core functionality
│   ├── agent.py         # Main Agent class
│   ├── config.py        # Configuration (pydantic-settings)
│   └── session.py       # Conversation session management
│
├── skills/              # Skill system
│   ├── base.py          # BaseSkill abstract class
│   ├── schema.py        # Metadata models
│   ├── loader.py        # Skill discovery
│   └── registry.py      # Skill registry singleton
│
├── cli/                 # Command-line interface
│   ├── main.py          # Typer app entry point
│   ├── run.py           # `agent run` command
│   ├── skill.py         # `agent skill` commands
│   └── serve.py         # `agent serve` command
│
├── api/                 # HTTP API
│   ├── app.py           # FastAPI application
│   ├── models.py        # Request/response models
│   ├── websocket.py     # WebSocket handler
│   └── routes/          # REST endpoints
│       ├── health.py
│       ├── query.py
│       └── skills.py
│
└── tui/                 # Terminal UI
    ├── app.py           # Textual application
    ├── screens/         # UI screens
    │   ├── chat.py
    │   └── skills.py
    ├── widgets/         # Custom widgets
    │   ├── message.py
    │   └── image_preview.py
    └── styles/
        └── app.tcss     # Textual CSS
```

## Core Components

### Agent Class

The central orchestrator that:
- Wraps the Claude API
- Manages conversation state
- Integrates with the skill system
- Streams responses

```python
class Agent:
    def __init__(self, config, skills, system_prompt):
        self.config = config
        self.registry = SkillRegistry.get_instance()
        self._session = Session()

    async def query(self, prompt: str) -> AsyncIterator[AgentResponse]:
        # 1. Build messages from session
        # 2. Get tool definitions from skills
        # 3. Stream response from Claude API
        # 4. Handle tool calls
        # 5. Yield response chunks
```

### Configuration

Uses `pydantic-settings` for type-safe configuration:

```python
class AgentConfig(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="AGENT_",
        env_file=".env",
    )

    anthropic_api_key: str | None = None
    api_host: str = "127.0.0.1"
    api_port: int = 8080
    # ...
```

Environment variables are automatically loaded:
- `AGENT_ANTHROPIC_API_KEY`
- `AGENT_API_HOST`
- `AGENT_API_PORT`
- etc.

### Session Management

Tracks conversation history:

```python
@dataclass
class Message:
    role: Literal["user", "assistant", "system"]
    content: str
    timestamp: datetime
    metadata: dict

@dataclass
class Session:
    id: str
    messages: list[Message]

    def add_message(self, role, content, **metadata): ...
    def get_history(self) -> list[dict]: ...
```

## Skill System

### BaseSkill

Abstract base class for all skills:

```python
class BaseSkill(ABC):
    @property
    @abstractmethod
    def name(self) -> str: ...

    @abstractmethod
    def get_tools(self) -> list[Callable]: ...

    # Provided methods:
    def get_tool_definitions(self) -> list[dict]: ...
    async def invoke_tool(self, name, args) -> dict: ...
```

### Skill Loader

Discovers skills from multiple sources:

```python
class SkillLoader:
    def discover_skills(self) -> dict[str, BaseSkill]:
        skills = {}

        # 1. Load from directories
        for skill_dir in self.skill_dirs:
            skills.update(self._load_from_directory(skill_dir))

        # 2. Load from entry points
        skills.update(self._load_from_entry_points())

        return skills
```

### Skill Registry

Singleton managing all loaded skills:

```python
class SkillRegistry:
    _instance: "SkillRegistry | None" = None

    @classmethod
    def get_instance(cls) -> "SkillRegistry": ...

    def load_skills(self, config): ...
    def list_skills(self) -> list[str]: ...
    def get_skill(self, name: str) -> BaseSkill: ...
```

### Tool Definition Flow

```
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  @tool_schema│───▶│  BaseSkill   │───▶│   Claude    │
│   decorator  │    │ get_tools()  │    │   tools[]   │
└──────────────┘    └──────────────┘    └──────────────┘

1. Developer defines tool with @tool_schema
2. BaseSkill collects tool functions
3. get_tool_definitions() generates Claude-compatible schema
4. Agent sends tools to Claude API
```

## Interface Layer

### CLI (Typer)

```
agent
├── run PROMPT           # Natural language query
├── skill
│   ├── list            # List skills
│   ├── info NAME       # Skill details
│   ├── tools NAME      # List tools
│   └── run NAME TOOL   # Invoke tool
├── serve               # Start HTTP server
├── tui                 # Launch TUI
└── version             # Show version
```

### HTTP API (FastAPI)

```
GET  /              # API info
GET  /health        # Health check
POST /query         # Natural language query (SSE)
GET  /skills        # List skills
GET  /skills/{name} # Get skill info
GET  /skills/{name}/tools
POST /skills/{name}/invoke
WS   /ws            # WebSocket
```

### TUI (Textual)

```
┌─ AgentApp ─────────────────────────────────────────┐
│  ┌─ ChatScreen ──────────────────────────────────┐ │
│  │  ┌─ ScrollableContainer ───────────────────┐  │ │
│  │  │  ┌─ UserMessage ─────────────────────┐  │  │ │
│  │  │  └───────────────────────────────────┘  │  │ │
│  │  │  ┌─ AssistantMessage ────────────────┐  │  │ │
│  │  │  └───────────────────────────────────┘  │  │ │
│  │  └─────────────────────────────────────────┘  │ │
│  │  ┌─ Input ─────────────────────────────────┐  │ │
│  │  └─────────────────────────────────────────┘  │ │
│  └───────────────────────────────────────────────┘ │
│  ┌─ SkillsScreen ────────────────────────────────┐ │
│  │  (pushed via Ctrl+S)                          │ │
│  └───────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────┘
```

## Data Flow

### Natural Language Query

```
User Input
    │
    ▼
┌──────────┐     ┌──────────┐     ┌──────────┐
│   CLI    │────▶│  Agent   │────▶│  Claude  │
│   TUI    │     │  query() │     │   API    │
│   API    │     └──────────┘     └────┬─────┘
└──────────┘          │                │
                      │                ▼
                      │         ┌──────────────┐
                      │         │   Response   │
                      │         │  (stream)    │
                      │         └──────┬───────┘
                      │                │
                      ▼                ▼
               ┌──────────────────────────────┐
               │     Tool Call?               │
               │  ┌─────────┐  ┌───────────┐  │
               │  │   Yes   │  │    No     │  │
               │  └────┬────┘  └─────┬─────┘  │
               └───────┼─────────────┼────────┘
                       │             │
                       ▼             │
               ┌──────────────┐      │
               │    Skill     │      │
               │ invoke_tool()│      │
               └──────┬───────┘      │
                      │              │
                      ▼              ▼
               ┌──────────────────────────────┐
               │      Response to User        │
               └──────────────────────────────┘
```

### Direct Skill Invocation

```
API Request
    │
    ▼
┌──────────────────┐
│  POST /skills/   │
│  {name}/invoke   │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  SkillRegistry   │
│   get_skill()    │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│     Skill        │
│  invoke_tool()   │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│   JSON Response  │
└──────────────────┘
```

## Extension Points

### Adding a New Skill

1. Create skill directory in `./skills/` or `~/.agent/skills/`
2. Add `SKILL.md` with metadata
3. Implement `BaseSkill` subclass in `skill.py`
4. Skills are auto-discovered on startup

### Adding a New Interface

1. Import `Agent` and `SkillRegistry` from core
2. Implement your interface (web, mobile, etc.)
3. Use `agent.query()` for natural language
4. Use `skill.invoke_tool()` for direct invocation

### Adding a New Provider (ImageGen)

1. Implement `BaseProvider` interface
2. Add to `providers/__init__.py`
3. Register in `ImageGenConfig`

## Concurrency Model

- **Async/await** throughout the stack
- **httpx** for async HTTP client
- **FastAPI** for async HTTP server
- **Textual workers** for TUI async operations
- **Single event loop** per process

```python
# All tools are async
async def my_tool(self, args: dict) -> dict:
    async with httpx.AsyncClient() as client:
        response = await client.get(...)
    return {...}

# Streaming uses async generators
async def query(self, prompt: str) -> AsyncIterator[Response]:
    async for chunk in self._stream_response():
        yield chunk
```

## Error Handling

```
┌──────────────────────────────────────────────────┐
│                Error Categories                   │
├──────────────────────────────────────────────────┤
│  Configuration Errors                            │
│  - Missing API keys                              │
│  - Invalid settings                              │
│                                                  │
│  Skill Errors                                    │
│  - Tool not found                                │
│  - Invalid arguments                             │
│  - Execution failure                             │
│                                                  │
│  API Errors                                      │
│  - Claude API failures                           │
│  - HTTP errors                                   │
│  - Timeout                                       │
│                                                  │
│  User Errors                                     │
│  - Invalid input                                 │
│  - Resource not found                            │
└──────────────────────────────────────────────────┘
```

All errors are caught and converted to structured responses:

```python
return {
    "content": [{"type": "text", "text": "Error: ..."}],
    "is_error": True
}
```

## Security Considerations

1. **API Keys** - Stored in environment variables, never logged
2. **File Access** - Skills should validate paths
3. **Input Validation** - Pydantic models validate all inputs
4. **Network** - Default bind to localhost only
5. **CORS** - Permissive by default, configure for production

## Testing Strategy

```
tests/
├── conftest.py           # Fixtures
├── test_skills/          # Skill system tests
│   ├── test_schema.py    # Metadata parsing
│   ├── test_loader.py    # Skill discovery
│   └── test_registry.py  # Registry operations
├── test_api/             # API tests
│   ├── test_health.py    # Health endpoints
│   └── test_skills.py    # Skill endpoints
├── test_cli/             # CLI tests
└── test_tui/             # TUI tests
```

Run tests:
```bash
uv run pytest
uv run pytest -v --tb=short
uv run pytest tests/test_skills/ -v
```

## Performance Considerations

1. **Skill Loading** - Lazy loading, cached in registry
2. **HTTP Client** - Connection pooling via httpx
3. **Streaming** - Chunk-based streaming for low latency
4. **Config Loading** - Cached after first load

## Future Considerations

- **Plugin System** - More sophisticated plugin architecture
- **Caching** - Response caching for repeated queries
- **Rate Limiting** - Built-in rate limiting
- **Authentication** - API key authentication
- **Persistence** - Session persistence to disk
- **Distributed** - Multi-process/multi-node support

## Next Steps

- [Creating Skills](skills/creating.md) - Build custom skills
- [API Reference](api.md) - HTTP API details
- [Agent Integration](agents/integration.md) - Agent-to-agent communication
