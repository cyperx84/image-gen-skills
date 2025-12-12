"""Tests for skill loader."""

import pytest
from agent.skills.loader import SkillLoader
from agent.skills.base import BaseSkill


class TestSkillLoader:
    """Tests for SkillLoader."""

    def test_discover_from_empty_dirs(self, temp_dir):
        """Test discovery with no skills."""
        loader = SkillLoader(skill_dirs=[temp_dir])
        skills = loader.discover_skills()

        assert skills == {}

    def test_discover_from_directory(self, sample_skill_dir, reset_registry):
        """Test discovering skills from directory."""
        loader = SkillLoader(skill_dirs=[sample_skill_dir])
        skills = loader.discover_skills()

        assert "test_skill" in skills
        assert isinstance(skills["test_skill"], BaseSkill)

    def test_skill_metadata_loaded(self, sample_skill_dir, reset_registry):
        """Test that skill metadata is loaded correctly."""
        loader = SkillLoader(skill_dirs=[sample_skill_dir])
        skills = loader.discover_skills()

        skill = skills["test_skill"]
        assert skill.metadata.name == "test_skill"
        assert skill.metadata.description == "A test skill for unit tests"
        assert skill.metadata.version == "1.0.0"

    def test_skill_tools_available(self, sample_skill_dir, reset_registry):
        """Test that skill tools are available."""
        loader = SkillLoader(skill_dirs=[sample_skill_dir])
        skills = loader.discover_skills()

        skill = skills["test_skill"]
        tools = skill.get_tools()

        assert len(tools) == 1
        assert tools[0].__name__ == "echo"

    def test_nonexistent_directory(self):
        """Test with non-existent directory."""
        from pathlib import Path

        loader = SkillLoader(skill_dirs=[Path("/nonexistent/path")])
        skills = loader.discover_skills()

        assert skills == {}
