"""Skill metadata models."""

import re
from typing import Any, Optional

import yaml
from pydantic import BaseModel, Field


class ToolParameter(BaseModel):
    """Parameter definition for a skill tool."""

    name: str
    type: str = "string"
    description: str = ""
    required: bool = False
    default: Optional[Any] = None


class ToolSchema(BaseModel):
    """Schema for a skill tool."""

    name: str
    description: str
    parameters: list[ToolParameter] = Field(default_factory=list)

    def to_json_schema(self) -> dict[str, Any]:
        """Convert to JSON Schema format for tool definition."""
        properties = {}
        required = []

        for param in self.parameters:
            properties[param.name] = {
                "type": param.type,
                "description": param.description,
            }
            if param.default is not None:
                properties[param.name]["default"] = param.default
            if param.required:
                required.append(param.name)

        return {
            "type": "object",
            "properties": properties,
            "required": required,
        }


class SkillMetadata(BaseModel):
    """Metadata parsed from SKILL.md frontmatter."""

    name: str
    description: str
    version: str = "1.0.0"
    author: Optional[str] = None
    tools: list[ToolSchema] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)

    @classmethod
    def from_markdown(cls, content: str) -> "SkillMetadata":
        """Parse SKILL.md with YAML frontmatter.

        Expected format:
        ```
        ---
        name: skill_name
        description: Skill description
        version: 1.0.0
        ---
        # Skill Title

        Additional documentation...
        ```
        """
        # Extract frontmatter between --- markers
        match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
        if match:
            try:
                frontmatter = yaml.safe_load(match.group(1))
                if isinstance(frontmatter, dict):
                    return cls(**frontmatter)
            except yaml.YAMLError:
                pass

        # Fallback: try to extract name from first heading
        heading_match = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
        name = heading_match.group(1) if heading_match else "unknown"

        # Use first paragraph as description
        paragraphs = re.split(r"\n\n+", content)
        description = ""
        for para in paragraphs:
            if para.strip() and not para.startswith("#") and not para.startswith("---"):
                description = para.strip()[:200]
                break

        return cls(name=name, description=description)

    def to_markdown(self) -> str:
        """Convert back to SKILL.md format."""
        frontmatter = {
            "name": self.name,
            "description": self.description,
            "version": self.version,
        }
        if self.author:
            frontmatter["author"] = self.author
        if self.tags:
            frontmatter["tags"] = self.tags

        yaml_content = yaml.dump(frontmatter, default_flow_style=False, sort_keys=False)
        return f"---\n{yaml_content}---\n\n# {self.name}\n\n{self.description}\n"
