# Skills Overview

Skills are modular capabilities that extend the agent. Each skill provides tools that the agent can use to perform specific tasks.

## What is a Skill?

A skill is a Python package that:
1. Defines one or more **tools** (functions the agent can call)
2. Provides **metadata** describing its capabilities
3. Optionally includes **configuration** for customization

```
skills/
└── my_skill/
    ├── SKILL.md       # Metadata and documentation
    ├── __init__.py    # Package initialization
    ├── skill.py       # Main skill class
    └── config.py      # Optional configuration
```

## How Skills Work

### Discovery

Skills are discovered from multiple sources:

1. **User Directory**: `~/.agent/skills/`
2. **Project Directory**: `./skills/`
3. **Entry Points**: `pyproject.toml` (`agent.skills` group)

### Loading

On startup, the agent:
1. Scans skill directories for `SKILL.md` files
2. Imports `skill.py` from each directory
3. Finds classes that inherit from `BaseSkill`
4. Registers them in the skill registry

### Tool Invocation

When the agent needs to use a skill:
1. The LLM decides to call a tool based on the user's request
2. The agent parses the tool call and routes it to the skill
3. The skill executes the tool and returns a result
4. The agent incorporates the result into its response

## Built-in Skills

### ImageGen

Image generation and editing using Google Gemini (Nano Banana).

**Tools:**
- `generate_image` - Create images from text
- `edit_image` - Modify existing images
- `list_providers` - Show available providers

**Example:**
```bash
agent skill run imagegen generate_image -p "a sunset"
```

See [ImageGen Documentation](imagegen.md) for details.

## Skill Registry

The `SkillRegistry` is a singleton that manages all loaded skills.

```python
from agent.skills.registry import SkillRegistry

# Get the registry
registry = SkillRegistry.get_instance()

# List skills
for name in registry.list_skills():
    skill = registry.get_skill(name)
    print(f"{skill.name}: {skill.metadata.description}")

# Check if a skill exists
if registry.has_skill("imagegen"):
    skill = registry.get_skill("imagegen")

# Manually register a skill
registry.register_skill(MySkill())
```

## Skill Metadata

Each skill has metadata from its `SKILL.md` file:

```yaml
---
name: my_skill
description: What this skill does
version: "1.0.0"
author: Your Name
tags:
  - category1
  - category2
---

# Skill Name

Extended documentation here...
```

Access metadata programmatically:

```python
skill = registry.get_skill("my_skill")
print(skill.metadata.name)         # "my_skill"
print(skill.metadata.description)  # "What this skill does"
print(skill.metadata.version)      # "1.0.0"
```

## Tool Definitions

Tools are defined as async methods on the skill class:

```python
class MySkill(BaseSkill):
    @tool_schema(
        arg1={"type": "string", "description": "...", "required": True},
        arg2={"type": "number", "required": False}
    )
    async def my_tool(self, args: dict) -> dict:
        """Tool description shown to the LLM."""
        result = args["arg1"]
        return {
            "content": [{"type": "text", "text": f"Result: {result}"}]
        }
```

### Tool Response Format

Tools must return a dict with a `content` key:

```python
# Simple text response
return {
    "content": [
        {"type": "text", "text": "Operation completed"}
    ]
}

# With metadata
return {
    "content": [
        {"type": "text", "text": "Image generated"}
    ],
    "metadata": {
        "image_path": "/path/to/image.png"
    }
}

# Error response
return {
    "content": [
        {"type": "text", "text": "Error: Something went wrong"}
    ],
    "is_error": True
}
```

## Direct Invocation

Skills can be invoked directly without going through the LLM:

### Via CLI

```bash
agent skill run SKILL_NAME TOOL_NAME -a '{"arg": "value"}'
```

### Via API

```bash
curl -X POST http://localhost:8080/skills/SKILL_NAME/invoke \
  -H "Content-Type: application/json" \
  -d '{"tool": "TOOL_NAME", "args": {"arg": "value"}}'
```

### Via Python

```python
skill = registry.get_skill("my_skill")
result = await skill.invoke_tool("my_tool", {"arg1": "value"})
```

## Skill Configuration

Skills can have their own configuration:

```python
# skills/my_skill/config.py
from pydantic import BaseModel
import os

class MySkillConfig(BaseModel):
    api_key: str | None = None
    default_option: str = "value"

    @classmethod
    def load(cls):
        return cls(
            api_key=os.environ.get("MY_SKILL_API_KEY"),
        )
```

```python
# skills/my_skill/skill.py
from .config import MySkillConfig

class MySkill(BaseSkill):
    def __init__(self, skill_path=None):
        super().__init__(skill_path)
        self.config = MySkillConfig.load()
```

## Skill Lifecycle

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Discover   │────▶│     Load     │────▶│   Register   │
└──────────────┘     └──────────────┘     └──────────────┘
       │                    │                    │
       ▼                    ▼                    ▼
  Scan dirs for       Import skill.py      Add to registry
  SKILL.md files      Find BaseSkill       Make available
                      subclass
```

## Best Practices

1. **Clear descriptions**: Write good tool descriptions for the LLM
2. **Validate inputs**: Check arguments before processing
3. **Handle errors gracefully**: Return `is_error: true` on failure
4. **Use async**: All tools should be async for non-blocking I/O
5. **Document parameters**: Use `@tool_schema` with descriptions

## Next Steps

- [Creating Skills](creating.md) - Build your own skill
- [ImageGen Skill](imagegen.md) - Example skill documentation
- [Architecture](../architecture.md) - System design details
