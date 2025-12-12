"""Tests for skill schema parsing."""

import pytest
from agent.skills.schema import SkillMetadata


class TestSkillMetadata:
    """Tests for SkillMetadata."""

    def test_from_markdown_with_frontmatter(self):
        """Test parsing SKILL.md with YAML frontmatter."""
        content = """---
name: test_skill
description: A test skill
version: "2.0.0"
author: Test Author
---

# Test Skill

Additional documentation here.
"""
        metadata = SkillMetadata.from_markdown(content)

        assert metadata.name == "test_skill"
        assert metadata.description == "A test skill"
        assert metadata.version == "2.0.0"
        assert metadata.author == "Test Author"

    def test_from_markdown_without_frontmatter(self):
        """Test parsing markdown without frontmatter."""
        content = """# My Skill

This is the skill description.

More content here.
"""
        metadata = SkillMetadata.from_markdown(content)

        assert metadata.name == "My Skill"
        assert "skill description" in metadata.description

    def test_from_markdown_empty(self):
        """Test parsing empty content."""
        metadata = SkillMetadata.from_markdown("")

        assert metadata.name == "unknown"
        assert metadata.description == ""

    def test_to_markdown(self):
        """Test converting metadata back to markdown."""
        metadata = SkillMetadata(
            name="test",
            description="Test description",
            version="1.0.0",
        )

        md = metadata.to_markdown()

        assert "name: test" in md
        assert "description: Test description" in md
        assert "# test" in md
