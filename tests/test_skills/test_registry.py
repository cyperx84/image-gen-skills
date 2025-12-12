"""Tests for skill registry."""

import pytest
from agent.skills.registry import SkillRegistry
from agent.skills.base import BaseSkill


class MockSkill(BaseSkill):
    """Mock skill for testing."""

    @property
    def name(self) -> str:
        return "mock_skill"

    def get_tools(self):
        return []


class TestSkillRegistry:
    """Tests for SkillRegistry."""

    def test_singleton(self, reset_registry):
        """Test that registry is a singleton."""
        r1 = SkillRegistry.get_instance()
        r2 = SkillRegistry.get_instance()

        assert r1 is r2

    def test_reset(self, reset_registry):
        """Test registry reset."""
        r1 = SkillRegistry.get_instance()
        SkillRegistry.reset()
        r2 = SkillRegistry.get_instance()

        assert r1 is not r2

    def test_register_skill(self, reset_registry):
        """Test manual skill registration."""
        registry = SkillRegistry.get_instance()
        skill = MockSkill()

        registry.register_skill(skill)

        assert registry.has_skill("mock_skill")
        assert registry.get_skill("mock_skill") is skill

    def test_unregister_skill(self, reset_registry):
        """Test skill unregistration."""
        registry = SkillRegistry.get_instance()
        skill = MockSkill()

        registry.register_skill(skill)
        registry.unregister_skill("mock_skill")

        assert not registry.has_skill("mock_skill")

    def test_get_nonexistent_skill(self, reset_registry):
        """Test getting non-existent skill."""
        registry = SkillRegistry.get_instance()

        with pytest.raises(KeyError):
            registry.get_skill("nonexistent")

    def test_list_skills(self, reset_registry):
        """Test listing skills."""
        registry = SkillRegistry.get_instance()
        skill = MockSkill()

        registry.register_skill(skill)
        skills = registry.list_skills()

        assert "mock_skill" in skills

    def test_len(self, reset_registry):
        """Test registry length."""
        registry = SkillRegistry.get_instance()

        assert len(registry) == 0

        registry.register_skill(MockSkill())

        assert len(registry) == 1
