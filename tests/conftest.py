"""Pytest configuration and fixtures."""

import pytest
from pathlib import Path
import tempfile


@pytest.fixture
def temp_dir():
    """Create a temporary directory for tests."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def sample_skill_dir(temp_dir):
    """Create a sample skill directory structure."""
    skill_dir = temp_dir / "test_skill"
    skill_dir.mkdir()

    # Create SKILL.md
    (skill_dir / "SKILL.md").write_text("""---
name: test_skill
description: A test skill for unit tests
version: "1.0.0"
---

# Test Skill

This is a test skill.
""")

    # Create __init__.py
    (skill_dir / "__init__.py").write_text("")

    # Create skill.py
    (skill_dir / "skill.py").write_text("""
from agent.skills.base import BaseSkill, tool_schema

class TestSkill(BaseSkill):
    @property
    def name(self) -> str:
        return "test_skill"

    def get_tools(self):
        return [self.echo]

    @tool_schema(
        message={"type": "string", "description": "Message to echo", "required": True}
    )
    async def echo(self, args: dict) -> dict:
        message = args.get("message", "")
        return {"content": [{"type": "text", "text": f"Echo: {message}"}]}
""")

    return temp_dir


@pytest.fixture
def reset_registry():
    """Reset the skill registry before and after tests."""
    from agent.skills.registry import SkillRegistry
    SkillRegistry.reset()
    yield
    SkillRegistry.reset()
