"""Skill discovery and loading."""

import importlib
import logging
import sys
from importlib.metadata import entry_points
from pathlib import Path
from typing import Optional, Type

from agent.skills.base import BaseSkill

logger = logging.getLogger(__name__)


class SkillLoader:
    """Discovers and loads skills from multiple sources.

    Skills can be loaded from:
    1. Directory structure (each subdirectory with SKILL.md is a skill)
    2. Python entry points (agent.skills group in pyproject.toml)
    """

    def __init__(self, skill_dirs: Optional[list[Path]] = None):
        """Initialize loader.

        Args:
            skill_dirs: List of directories to search for skills
        """
        self.skill_dirs = skill_dirs or []

    def discover_skills(self) -> dict[str, BaseSkill]:
        """Discover all available skills.

        Returns:
            Dict mapping skill names to skill instances
        """
        skills: dict[str, BaseSkill] = {}

        # 1. Load from directories
        for skill_dir in self.skill_dirs:
            if skill_dir.exists():
                dir_skills = self._load_from_directory(skill_dir)
                skills.update(dir_skills)
                logger.debug(f"Loaded {len(dir_skills)} skills from {skill_dir}")

        # 2. Load from entry points
        ep_skills = self._load_from_entry_points()
        skills.update(ep_skills)
        logger.debug(f"Loaded {len(ep_skills)} skills from entry points")

        return skills

    def _load_from_directory(self, base_dir: Path) -> dict[str, BaseSkill]:
        """Load skills from a directory structure.

        Expected structure:
            base_dir/
                skill_name/
                    SKILL.md
                    skill.py (contains SkillClass(BaseSkill))
                    __init__.py
        """
        skills: dict[str, BaseSkill] = {}

        for skill_path in base_dir.iterdir():
            if not skill_path.is_dir():
                continue

            skill_md = skill_path / "SKILL.md"
            if not skill_md.exists():
                continue

            try:
                skill = self._load_skill_module(skill_path)
                if skill:
                    skills[skill.name] = skill
                    logger.info(f"Loaded skill '{skill.name}' from {skill_path}")
            except Exception as e:
                logger.warning(f"Failed to load skill from {skill_path}: {e}")

        return skills

    def _load_skill_module(self, skill_path: Path) -> Optional[BaseSkill]:
        """Import and instantiate skill from path.

        Looks for a BaseSkill subclass in skill_path/skill.py
        """
        skill_name = skill_path.name

        # Add parent to sys.path temporarily
        parent_path = str(skill_path.parent)
        if parent_path not in sys.path:
            sys.path.insert(0, parent_path)

        try:
            # Try to import skill.py from the skill directory
            module_name = f"{skill_name}.skill"

            # Clear from cache if already imported (for reloading)
            if module_name in sys.modules:
                del sys.modules[module_name]

            module = importlib.import_module(module_name)

            # Find BaseSkill subclass
            skill_class = self._find_skill_class(module)
            if skill_class:
                return skill_class(skill_path=skill_path)

            logger.warning(f"No BaseSkill subclass found in {skill_path}/skill.py")
            return None

        except ImportError as e:
            logger.debug(f"Could not import {skill_path}: {e}")
            return None

    def _find_skill_class(self, module) -> Optional[Type[BaseSkill]]:
        """Find BaseSkill subclass in module."""
        for attr_name in dir(module):
            attr = getattr(module, attr_name)
            if (
                isinstance(attr, type)
                and issubclass(attr, BaseSkill)
                and attr is not BaseSkill
            ):
                return attr
        return None

    def _load_from_entry_points(self) -> dict[str, BaseSkill]:
        """Load skills from pyproject.toml entry points.

        Entry points are defined as:
            [project.entry-points."agent.skills"]
            imagegen = "skills.imagegen.skill:ImageGenSkill"
        """
        skills: dict[str, BaseSkill] = {}

        try:
            eps = entry_points(group="agent.skills")
        except TypeError:
            # Python < 3.10 compatibility
            all_eps = entry_points()
            eps = all_eps.get("agent.skills", [])

        for ep in eps:
            try:
                skill_class = ep.load()
                skill = skill_class()
                skills[skill.name] = skill
                logger.info(f"Loaded skill '{skill.name}' from entry point '{ep.name}'")
            except Exception as e:
                logger.warning(f"Failed to load skill from entry point '{ep.name}': {e}")

        return skills

    def load_skill(self, name: str) -> Optional[BaseSkill]:
        """Load a specific skill by name.

        Args:
            name: Skill name to load

        Returns:
            Skill instance if found, None otherwise
        """
        all_skills = self.discover_skills()
        return all_skills.get(name)
