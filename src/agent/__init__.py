"""Agent CLI/TUI with extensible skill system."""

from agent.core.agent import Agent
from agent.core.config import AgentConfig
from agent.core.session import Message, Session
from agent.skills.base import BaseSkill
from agent.skills.registry import SkillRegistry

__version__ = "0.1.0"

__all__ = [
    "Agent",
    "AgentConfig",
    "BaseSkill",
    "Message",
    "Session",
    "SkillRegistry",
]
