"""Abstract base class for skills."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Callable, Optional

from agent.skills.schema import SkillMetadata


class BaseSkill(ABC):
    """Abstract base class for all skills.

    Skills are modular capabilities that can be loaded by the agent.
    Each skill exposes tools that can be invoked by the agent or directly.

    Example:
        class MySkill(BaseSkill):
            @property
            def name(self) -> str:
                return "my_skill"

            def get_tools(self) -> list[Callable]:
                return [self.my_tool]

            async def my_tool(self, args: dict) -> dict:
                return {"content": [{"type": "text", "text": "Result"}]}
    """

    def __init__(self, skill_path: Optional[Path] = None):
        """Initialize skill.

        Args:
            skill_path: Optional path to skill directory containing SKILL.md
        """
        self.skill_path = skill_path
        self._metadata: Optional[SkillMetadata] = None
        self._tools_cache: Optional[dict[str, Callable]] = None

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique skill identifier.

        This should be a short, lowercase identifier like 'imagegen' or 'weather'.
        """
        pass

    @property
    def metadata(self) -> SkillMetadata:
        """Parsed SKILL.md metadata."""
        if self._metadata is None:
            self._metadata = self._load_metadata()
        return self._metadata

    def _load_metadata(self) -> SkillMetadata:
        """Parse SKILL.md frontmatter and content."""
        if self.skill_path:
            skill_md = self.skill_path / "SKILL.md"
            if skill_md.exists():
                return SkillMetadata.from_markdown(skill_md.read_text())
        return SkillMetadata(name=self.name, description=f"{self.name} skill")

    @abstractmethod
    def get_tools(self) -> list[Callable]:
        """Return list of tool functions.

        Each tool should be an async function that takes a dict of args
        and returns a dict with 'content' key containing result blocks.

        Example return format:
            {
                "content": [
                    {"type": "text", "text": "Result message"}
                ]
            }
        """
        pass

    def get_tool_names(self) -> list[str]:
        """Return tool names prefixed for MCP.

        Returns names like 'mcp__skillname__toolname'.
        """
        return [f"mcp__{self.name}__{t.__name__}" for t in self.get_tools()]

    def get_tool_map(self) -> dict[str, Callable]:
        """Return mapping of tool names to functions."""
        if self._tools_cache is None:
            self._tools_cache = {t.__name__: t for t in self.get_tools()}
        return self._tools_cache

    async def invoke_tool(self, tool_name: str, args: dict[str, Any]) -> dict[str, Any]:
        """Directly invoke a tool without going through LLM.

        Args:
            tool_name: Name of the tool to invoke
            args: Arguments to pass to the tool

        Returns:
            Tool result dict with 'content' key

        Raises:
            ValueError: If tool is not found
        """
        tool_map = self.get_tool_map()
        if tool_name not in tool_map:
            raise ValueError(f"Unknown tool '{tool_name}' in skill '{self.name}'")
        return await tool_map[tool_name](args)

    def get_tool_definitions(self) -> list[dict[str, Any]]:
        """Get tool definitions in Claude tool format.

        Returns list of tool definitions suitable for Claude API.
        """
        definitions = []
        for tool_func in self.get_tools():
            # Extract docstring and type hints
            doc = tool_func.__doc__ or ""
            name = tool_func.__name__

            # Get input schema from function annotations if available
            input_schema = getattr(tool_func, "_input_schema", {"type": "object"})

            definitions.append({
                "name": f"mcp__{self.name}__{name}",
                "description": doc.strip().split("\n")[0] if doc else f"{name} tool",
                "input_schema": input_schema,
            })

        return definitions

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(name={self.name!r})>"


def tool_schema(**schema: Any) -> Callable:
    """Decorator to attach input schema to a tool function.

    Example:
        @tool_schema(
            prompt={"type": "string", "description": "The prompt"},
            temperature={"type": "number", "default": 0.7}
        )
        async def my_tool(self, args: dict) -> dict:
            ...
    """
    def decorator(func: Callable) -> Callable:
        properties = {}
        required = []

        for name, config in schema.items():
            properties[name] = {
                "type": config.get("type", "string"),
                "description": config.get("description", ""),
            }
            if "default" in config:
                properties[name]["default"] = config["default"]
            if config.get("required", True):
                required.append(name)

        func._input_schema = {
            "type": "object",
            "properties": properties,
            "required": required,
        }
        return func

    return decorator
