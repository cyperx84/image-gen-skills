"""Tests for skills API endpoints."""

import pytest
from httpx import AsyncClient, ASGITransport

from agent.api.app import app
from agent.skills.registry import SkillRegistry
from agent.skills.base import BaseSkill, tool_schema


class TestSkill(BaseSkill):
    """Test skill for API tests."""

    @property
    def name(self) -> str:
        return "api_test_skill"

    def get_tools(self):
        return [self.greet]

    @tool_schema(
        name={"type": "string", "description": "Name to greet", "required": True}
    )
    async def greet(self, args: dict) -> dict:
        name = args.get("name", "World")
        return {"content": [{"type": "text", "text": f"Hello, {name}!"}]}


@pytest.fixture
async def client():
    """Create async test client."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.fixture
def registered_skill():
    """Register test skill."""
    registry = SkillRegistry.get_instance()
    skill = TestSkill()
    registry.register_skill(skill)
    yield skill
    registry.unregister_skill(skill.name)


@pytest.mark.asyncio
async def test_list_skills(client, registered_skill):
    """Test listing skills."""
    response = await client.get("/skills")

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

    skill_names = [s["name"] for s in data]
    assert "api_test_skill" in skill_names


@pytest.mark.asyncio
async def test_get_skill(client, registered_skill):
    """Test getting specific skill."""
    response = await client.get("/skills/api_test_skill")

    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "api_test_skill"
    assert "greet" in data["tools"]


@pytest.mark.asyncio
async def test_get_nonexistent_skill(client):
    """Test getting non-existent skill."""
    response = await client.get("/skills/nonexistent")

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_invoke_skill(client, registered_skill):
    """Test invoking skill tool."""
    response = await client.post(
        "/skills/api_test_skill/invoke",
        json={"tool": "greet", "args": {"name": "Test"}},
    )

    assert response.status_code == 200
    data = response.json()
    assert not data["is_error"]
    assert "Hello, Test!" in str(data["result"])


@pytest.mark.asyncio
async def test_invoke_nonexistent_tool(client, registered_skill):
    """Test invoking non-existent tool."""
    response = await client.post(
        "/skills/api_test_skill/invoke",
        json={"tool": "nonexistent", "args": {}},
    )

    assert response.status_code == 400
