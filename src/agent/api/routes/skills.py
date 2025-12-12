"""Skill management endpoints."""

from fastapi import APIRouter, HTTPException

from agent.api.models import InvokeRequest, InvokeResponse, SkillInfo, ToolInfo
from agent.skills.registry import SkillRegistry

router = APIRouter()


@router.get("", response_model=list[SkillInfo])
async def list_skills():
    """List all available skills.

    Returns information about each loaded skill including name,
    description, and available tools.
    """
    registry = SkillRegistry.get_instance()

    skills = []
    for skill in registry:
        skills.append(
            SkillInfo(
                name=skill.name,
                description=skill.metadata.description,
                version=skill.metadata.version,
                tools=[t.__name__ for t in skill.get_tools()],
            )
        )

    return skills


@router.get("/{skill_name}", response_model=SkillInfo)
async def get_skill(skill_name: str):
    """Get information about a specific skill."""
    registry = SkillRegistry.get_instance()

    try:
        skill = registry.get_skill(skill_name)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Skill not found: {skill_name}")

    return SkillInfo(
        name=skill.name,
        description=skill.metadata.description,
        version=skill.metadata.version,
        tools=[t.__name__ for t in skill.get_tools()],
    )


@router.get("/{skill_name}/tools", response_model=list[ToolInfo])
async def list_skill_tools(skill_name: str):
    """List tools available in a skill."""
    registry = SkillRegistry.get_instance()

    try:
        skill = registry.get_skill(skill_name)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Skill not found: {skill_name}")

    tools = []
    for tool_func in skill.get_tools():
        doc = tool_func.__doc__ or ""
        first_line = doc.strip().split("\n")[0] if doc else "No description"

        # Get input schema
        input_schema = getattr(tool_func, "_input_schema", {"type": "object"})

        tools.append(
            ToolInfo(
                name=tool_func.__name__,
                description=first_line,
                input_schema=input_schema,
            )
        )

    return tools


@router.post("/{skill_name}/invoke", response_model=InvokeResponse)
async def invoke_skill(skill_name: str, request: InvokeRequest):
    """Directly invoke a skill tool.

    This endpoint allows direct tool invocation without going through
    the AI agent. Useful for programmatic access and agent-to-agent
    communication.

    Example:
        ```bash
        curl -X POST http://localhost:8080/skills/imagegen/invoke \\
            -H "Content-Type: application/json" \\
            -d '{
                "tool": "generate_image",
                "args": {"prompt": "a sunset over mountains"}
            }'
        ```
    """
    registry = SkillRegistry.get_instance()

    try:
        skill = registry.get_skill(skill_name)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Skill not found: {skill_name}")

    try:
        result = await skill.invoke_tool(request.tool, request.args)
        is_error = result.get("is_error", False)
        return InvokeResponse(result=result, is_error=is_error)

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Tool execution failed: {e}")
