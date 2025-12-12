# Creating Skills

This guide walks through creating a custom skill from scratch.

## Quick Start

### 1. Create Skill Directory

```bash
mkdir -p skills/my_skill
```

### 2. Create SKILL.md

```markdown
---
name: my_skill
description: Brief description of what this skill does
version: "1.0.0"
---

# My Skill

Extended documentation for humans and AI agents.

## Tools

### my_tool
Description of what this tool does.

**Parameters:**
- `param1` (required): Description
- `param2` (optional): Description
```

### 3. Create skill.py

```python
from agent.skills.base import BaseSkill, tool_schema

class MySkill(BaseSkill):
    @property
    def name(self) -> str:
        return "my_skill"

    def get_tools(self):
        return [self.my_tool]

    @tool_schema(
        param1={"type": "string", "description": "Required parameter", "required": True},
        param2={"type": "string", "description": "Optional parameter", "required": False}
    )
    async def my_tool(self, args: dict) -> dict:
        """Brief description shown to the LLM."""
        param1 = args.get("param1", "")
        param2 = args.get("param2", "default")

        # Do something...
        result = f"Processed: {param1}, {param2}"

        return {
            "content": [{"type": "text", "text": result}]
        }
```

### 4. Create __init__.py

```python
from .skill import MySkill

__all__ = ["MySkill"]
```

### 5. Test It

```bash
agent skill list
agent skill run my_skill my_tool -a '{"param1": "hello"}'
```

---

## Detailed Guide

### BaseSkill Interface

All skills must inherit from `BaseSkill` and implement:

```python
from agent.skills.base import BaseSkill

class MySkill(BaseSkill):
    @property
    def name(self) -> str:
        """Unique identifier for the skill."""
        return "my_skill"

    def get_tools(self) -> list:
        """Return list of tool methods."""
        return [self.tool1, self.tool2]
```

### The `@tool_schema` Decorator

Define parameter schemas for tools:

```python
from agent.skills.base import tool_schema

@tool_schema(
    name={
        "type": "string",
        "description": "User's name",
        "required": True
    },
    age={
        "type": "number",
        "description": "User's age",
        "required": False,
        "default": 0
    },
    tags={
        "type": "array",
        "description": "List of tags",
        "required": False
    }
)
async def greet(self, args: dict) -> dict:
    """Greet a user by name."""
    name = args.get("name", "World")
    age = args.get("age", 0)
    tags = args.get("tags", [])

    greeting = f"Hello, {name}!"
    if age:
        greeting += f" You are {age} years old."
    if tags:
        greeting += f" Tags: {', '.join(tags)}"

    return {"content": [{"type": "text", "text": greeting}]}
```

### Parameter Types

| Type | JSON Schema | Python |
|------|-------------|--------|
| String | `"type": "string"` | `str` |
| Number | `"type": "number"` | `int` or `float` |
| Boolean | `"type": "boolean"` | `bool` |
| Array | `"type": "array"` | `list` |
| Object | `"type": "object"` | `dict` |

### Tool Response Format

All tools must return a dict with a `content` key:

```python
# Basic text response
return {
    "content": [
        {"type": "text", "text": "Your result here"}
    ]
}

# Multiple content blocks
return {
    "content": [
        {"type": "text", "text": "First part"},
        {"type": "text", "text": "Second part"}
    ]
}

# With metadata (for programmatic access)
return {
    "content": [
        {"type": "text", "text": "Created file: output.txt"}
    ],
    "metadata": {
        "file_path": "output.txt",
        "size": 1024
    }
}

# Error response
return {
    "content": [
        {"type": "text", "text": "Error: File not found"}
    ],
    "is_error": True
}
```

### Adding Configuration

Create a configuration class for your skill:

```python
# skills/my_skill/config.py
import os
from pydantic import BaseModel, Field

class MySkillConfig(BaseModel):
    api_key: str | None = Field(default=None, description="API key for external service")
    timeout: int = Field(default=30, description="Request timeout in seconds")
    output_dir: str = Field(default="./output", description="Output directory")

    @classmethod
    def load(cls) -> "MySkillConfig":
        return cls(
            api_key=os.environ.get("MY_SKILL_API_KEY"),
            timeout=int(os.environ.get("MY_SKILL_TIMEOUT", "30")),
            output_dir=os.environ.get("MY_SKILL_OUTPUT_DIR", "./output"),
        )
```

Use it in your skill:

```python
# skills/my_skill/skill.py
from .config import MySkillConfig

class MySkill(BaseSkill):
    def __init__(self, skill_path=None):
        super().__init__(skill_path)
        self.config = MySkillConfig.load()

    @tool_schema(...)
    async def my_tool(self, args: dict) -> dict:
        if not self.config.api_key:
            return {
                "content": [{"type": "text", "text": "Error: MY_SKILL_API_KEY not set"}],
                "is_error": True
            }
        # Use self.config.api_key, self.config.timeout, etc.
```

### Making HTTP Requests

Use `httpx` for async HTTP:

```python
import httpx

class APISkill(BaseSkill):
    @tool_schema(query={"type": "string", "required": True})
    async def search(self, args: dict) -> dict:
        """Search an external API."""
        query = args["query"]

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                "https://api.example.com/search",
                params={"q": query},
                headers={"Authorization": f"Bearer {self.config.api_key}"}
            )

            if response.status_code != 200:
                return {
                    "content": [{"type": "text", "text": f"API error: {response.status_code}"}],
                    "is_error": True
                }

            data = response.json()
            return {
                "content": [{"type": "text", "text": f"Found: {data}"}],
                "metadata": {"results": data}
            }
```

### File Operations

Handle files carefully:

```python
from pathlib import Path

class FileSkill(BaseSkill):
    @tool_schema(
        filename={"type": "string", "required": True},
        content={"type": "string", "required": True}
    )
    async def write_file(self, args: dict) -> dict:
        """Write content to a file."""
        filename = args["filename"]
        content = args["content"]

        # Validate path (security!)
        path = Path(filename).resolve()
        if not str(path).startswith(str(Path.cwd())):
            return {
                "content": [{"type": "text", "text": "Error: Path outside working directory"}],
                "is_error": True
            }

        # Ensure directory exists
        path.parent.mkdir(parents=True, exist_ok=True)

        # Write file
        path.write_text(content)

        return {
            "content": [{"type": "text", "text": f"Written: {path}"}],
            "metadata": {"path": str(path), "size": len(content)}
        }
```

### Error Handling

Always handle errors gracefully:

```python
@tool_schema(...)
async def risky_operation(self, args: dict) -> dict:
    """Operation that might fail."""
    try:
        result = await self._do_something(args)
        return {
            "content": [{"type": "text", "text": f"Success: {result}"}]
        }
    except ValueError as e:
        return {
            "content": [{"type": "text", "text": f"Invalid input: {e}"}],
            "is_error": True
        }
    except httpx.HTTPError as e:
        return {
            "content": [{"type": "text", "text": f"Network error: {e}"}],
            "is_error": True
        }
    except Exception as e:
        return {
            "content": [{"type": "text", "text": f"Unexpected error: {e}"}],
            "is_error": True
        }
```

---

## Complete Example: Weather Skill

```python
# skills/weather/SKILL.md
"""
---
name: weather
description: Get weather forecasts and current conditions
version: "1.0.0"
---

# Weather Skill

Get weather information for any city.

## Tools

### get_weather
Get current weather for a city.

### get_forecast
Get 5-day forecast for a city.
"""

# skills/weather/__init__.py
from .skill import WeatherSkill
__all__ = ["WeatherSkill"]

# skills/weather/config.py
import os
from pydantic import BaseModel

class WeatherConfig(BaseModel):
    api_key: str | None = None
    units: str = "metric"  # metric or imperial

    @classmethod
    def load(cls):
        return cls(
            api_key=os.environ.get("WEATHER_API_KEY"),
            units=os.environ.get("WEATHER_UNITS", "metric"),
        )

# skills/weather/skill.py
import httpx
from agent.skills.base import BaseSkill, tool_schema
from .config import WeatherConfig

class WeatherSkill(BaseSkill):
    BASE_URL = "https://api.openweathermap.org/data/2.5"

    def __init__(self, skill_path=None):
        super().__init__(skill_path)
        self.config = WeatherConfig.load()

    @property
    def name(self) -> str:
        return "weather"

    def get_tools(self):
        return [self.get_weather, self.get_forecast]

    @tool_schema(
        city={"type": "string", "description": "City name", "required": True}
    )
    async def get_weather(self, args: dict) -> dict:
        """Get current weather for a city."""
        if not self.config.api_key:
            return {
                "content": [{"type": "text", "text": "Error: WEATHER_API_KEY not set"}],
                "is_error": True
            }

        city = args["city"]

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.BASE_URL}/weather",
                params={
                    "q": city,
                    "appid": self.config.api_key,
                    "units": self.config.units,
                }
            )

            if response.status_code == 404:
                return {
                    "content": [{"type": "text", "text": f"City not found: {city}"}],
                    "is_error": True
                }

            if response.status_code != 200:
                return {
                    "content": [{"type": "text", "text": f"API error: {response.status_code}"}],
                    "is_error": True
                }

            data = response.json()
            temp = data["main"]["temp"]
            desc = data["weather"][0]["description"]
            unit = "°C" if self.config.units == "metric" else "°F"

            return {
                "content": [{
                    "type": "text",
                    "text": f"Weather in {city}: {temp}{unit}, {desc}"
                }],
                "metadata": {"raw": data}
            }

    @tool_schema(
        city={"type": "string", "description": "City name", "required": True}
    )
    async def get_forecast(self, args: dict) -> dict:
        """Get 5-day forecast for a city."""
        # Similar implementation...
        pass
```

---

## Registering via Entry Points

For distributable skills, use entry points in `pyproject.toml`:

```toml
[project.entry-points."agent.skills"]
weather = "my_package.weather:WeatherSkill"
```

This allows the skill to be discovered automatically when the package is installed.

---

## Testing Skills

### Unit Tests

```python
# tests/test_skills/test_weather.py
import pytest
from skills.weather.skill import WeatherSkill

@pytest.fixture
def weather_skill():
    return WeatherSkill()

@pytest.mark.asyncio
async def test_get_weather_no_api_key(weather_skill):
    result = await weather_skill.get_weather({"city": "London"})
    assert result["is_error"]
    assert "API_KEY" in result["content"][0]["text"]

@pytest.mark.asyncio
async def test_get_weather_success(weather_skill, monkeypatch):
    monkeypatch.setenv("WEATHER_API_KEY", "test-key")
    # Mock HTTP response...
    result = await weather_skill.get_weather({"city": "London"})
    assert not result.get("is_error", False)
```

### Integration Tests

```bash
# Test via CLI
agent skill run weather get_weather -a '{"city": "London"}'

# Test via API
curl -X POST http://localhost:8080/skills/weather/invoke \
  -H "Content-Type: application/json" \
  -d '{"tool": "get_weather", "args": {"city": "London"}}'
```

---

## Best Practices

1. **Clear tool descriptions** - The LLM uses these to decide when to call your tool
2. **Validate all inputs** - Don't trust user input
3. **Handle errors gracefully** - Always return structured error responses
4. **Use async** - All tools should be async for non-blocking I/O
5. **Document parameters** - Use `@tool_schema` with detailed descriptions
6. **Provide metadata** - Include useful data for programmatic access
7. **Security first** - Validate paths, sanitize inputs, limit scope
8. **Test thoroughly** - Unit tests, integration tests, edge cases

---

## Next Steps

- [Skills Overview](overview.md) - How skills work
- [ImageGen Skill](imagegen.md) - Example skill
- [Agent Integration](../agents/integration.md) - Agent-to-agent communication
