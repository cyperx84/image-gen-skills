"""Singleton skill registry."""

import logging
from typing import Optional

from agent.core.config import AgentConfig
from agent.skills.base import BaseSkill
from agent.skills.loader import SkillLoader

logger = logging.getLogger(__name__)


class SkillRegistry:
    """Singleton registry for all loaded skills.

    Usage:
        registry = SkillRegistry.get_instance()
        registry.load_skills()

        for name in registry.list_skills():
            skill = registry.get_skill(name)
            print(f"{name}: {skill.metadata.description}")
    """

    _instance: Optional["SkillRegistry"] = None

    def __init__(self):
        """Initialize registry (use get_instance() instead)."""
        self._skills: dict[str, BaseSkill] = {}
        self._loaded = False
        self._config: Optional[AgentConfig] = None

    @classmethod
    def get_instance(cls) -> "SkillRegistry":
        """Get singleton registry instance."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @classmethod
    def reset(cls) -> None:
        """Reset singleton (useful for testing)."""
        cls._instance = None

    def load_skills(self, config: Optional[AgentConfig] = None) -> None:
        """Load all skills from configured sources.

        Args:
            config: Optional config override
        """
        if self._loaded:
            return

        self._config = config or AgentConfig.load()

        loader = SkillLoader(
            skill_dirs=[
                self._config.user_skills_dir,
                self._config.local_skills_dir,
            ]
        )

        self._skills = loader.discover_skills()
        self._loaded = True

        logger.info(f"Loaded {len(self._skills)} skills: {list(self._skills.keys())}")

    def reload_skills(self) -> None:
        """Force reload all skills."""
        self._loaded = False
        self._skills.clear()
        self.load_skills(self._config)

    def list_skills(self) -> list[str]:
        """List all skill names."""
        if not self._loaded:
            self.load_skills()
        return list(self._skills.keys())

    def get_skill(self, name: str) -> BaseSkill:
        """Get skill by name.

        Args:
            name: Skill name

        Returns:
            Skill instance

        Raises:
            KeyError: If skill not found
        """
        if not self._loaded:
            self.load_skills()

        if name not in self._skills:
            raise KeyError(f"Skill not found: {name}")
        return self._skills[name]

    def has_skill(self, name: str) -> bool:
        """Check if skill exists."""
        if not self._loaded:
            self.load_skills()
        return name in self._skills

    def register_skill(self, skill: BaseSkill) -> None:
        """Manually register a skill.

        Args:
            skill: Skill instance to register
        """
        self._skills[skill.name] = skill
        logger.info(f"Registered skill: {skill.name}")

    def unregister_skill(self, name: str) -> None:
        """Remove a skill from registry.

        Args:
            name: Skill name to remove
        """
        if name in self._skills:
            del self._skills[name]
            logger.info(f"Unregistered skill: {name}")

    def get_all_tool_definitions(self) -> list[dict]:
        """Get tool definitions from all skills.

        Returns:
            List of tool definitions for Claude API
        """
        if not self._loaded:
            self.load_skills()

        definitions = []
        for skill in self._skills.values():
            definitions.extend(skill.get_tool_definitions())
        return definitions

    def __len__(self) -> int:
        return len(self._skills)

    def __iter__(self):
        if not self._loaded:
            self.load_skills()
        return iter(self._skills.values())
