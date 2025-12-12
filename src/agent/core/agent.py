"""Main Agent class wrapping DeepSeek API with skill integration."""

import logging
from dataclasses import dataclass
from typing import Any, AsyncIterator, Optional

import httpx

from agent.core.config import AgentConfig
from agent.core.session import Session
from agent.skills.registry import SkillRegistry

logger = logging.getLogger(__name__)


@dataclass
class AgentResponse:
    """Response from agent query."""

    content: str
    role: str = "assistant"
    tool_calls: list[dict] = None
    metadata: dict = None

    def __post_init__(self):
        if self.tool_calls is None:
            self.tool_calls = []
        if self.metadata is None:
            self.metadata = {}


class Agent:
    """Main agent wrapper with skill integration.

    The agent uses Claude API directly and integrates with the skill system
    to provide tool-use capabilities.

    Usage:
        agent = Agent()

        # Streaming query
        async for response in agent.query("Generate an image of a sunset"):
            print(response.content)

        # Direct skill invocation
        result = await agent.invoke_skill("imagegen", "generate_image", {"prompt": "sunset"})
    """

    def __init__(
        self,
        config: Optional[AgentConfig] = None,
        skills: Optional[list[str]] = None,
        system_prompt: Optional[str] = None,
    ):
        """Initialize agent.

        Args:
            config: Agent configuration
            skills: List of skill names to enable (None = all)
            system_prompt: Optional system prompt override
        """
        self.config = config or AgentConfig.load()
        self.registry = SkillRegistry.get_instance()
        self.registry.load_skills(self.config)

        self._enabled_skills = skills
        self._system_prompt = system_prompt or self._default_system_prompt()
        self._session = Session()

    def _default_system_prompt(self) -> str:
        """Generate default system prompt with skill info."""
        skill_info = []
        for name in self._get_enabled_skills():
            skill = self.registry.get_skill(name)
            tools = ", ".join(t.__name__ for t in skill.get_tools())
            skill_info.append(f"- {name}: {skill.metadata.description} (tools: {tools})")

        skills_section = "\n".join(skill_info) if skill_info else "No skills loaded."

        return f"""You are a helpful AI assistant with access to various skills.

Available skills:
{skills_section}

When a user asks you to perform a task that matches a skill's capabilities,
use the appropriate tool to complete the task. Always explain what you're doing."""

    def _get_enabled_skills(self) -> list[str]:
        """Get list of enabled skill names."""
        if self._enabled_skills is not None:
            return self._enabled_skills
        return self.registry.list_skills()

    def _get_tools(self) -> list[dict]:
        """Get tool definitions for enabled skills."""
        tools = []
        for name in self._get_enabled_skills():
            try:
                skill = self.registry.get_skill(name)
                tools.extend(skill.get_tool_definitions())
            except KeyError:
                logger.warning(f"Skill not found: {name}")
        return tools

    async def query(
        self,
        prompt: str,
        stream: bool = True,
    ) -> AsyncIterator[AgentResponse]:
        """Send query and stream responses.

        Args:
            prompt: User prompt
            stream: Whether to stream responses

        Yields:
            AgentResponse objects as they arrive
        """
        # Add user message to session
        self._session.add_message("user", prompt)

        # Build messages
        messages = self._session.get_history()

        # Get tools
        tools = self._get_tools()

        # Make API request
        api_key = self.config.deepseek_api_key
        if not api_key:
            yield AgentResponse(
                content="Error: DEEPSEEK_API_KEY not set. Please set AGENT_DEEPSEEK_API_KEY environment variable.",
            )
            return

        async with httpx.AsyncClient(timeout=300.0) as client:
            try:
                async for response in self._stream_deepseek_response(
                    client, api_key, messages, tools
                ):
                    yield response

            except httpx.HTTPError as e:
                yield AgentResponse(content=f"API error: {e}")

    async def _stream_deepseek_response(
        self,
        client: httpx.AsyncClient,
        api_key: str,
        messages: list[dict],
        tools: list[dict],
    ) -> AsyncIterator[AgentResponse]:
        """Stream response from DeepSeek API (OpenAI-compatible)."""
        # Convert to OpenAI format - system message as first message
        openai_messages = [{"role": "system", "content": self._system_prompt}]
        openai_messages.extend(messages)

        payload = {
            "model": self.config.default_model,
            "max_tokens": 4096,
            "messages": openai_messages,
            "stream": True,
        }

        # Convert tools to OpenAI format if present
        if tools:
            openai_tools = self._convert_tools_to_openai_format(tools)
            if openai_tools:
                payload["tools"] = openai_tools

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        }

        api_url = f"{self.config.deepseek_base_url}/chat/completions"

        async with client.stream(
            "POST",
            api_url,
            json=payload,
            headers=headers,
        ) as response:
            if response.status_code != 200:
                error_text = await response.aread()
                yield AgentResponse(content=f"API error ({response.status_code}): {error_text.decode()}")
                return

            content_buffer = ""
            tool_calls_buffer: dict[int, dict] = {}

            async for line in response.aiter_lines():
                if not line.startswith("data: "):
                    continue

                data = line[6:]
                if data == "[DONE]":
                    break

                try:
                    import json
                    event = json.loads(data)
                    choices = event.get("choices", [])
                    if not choices:
                        continue

                    delta = choices[0].get("delta", {})
                    finish_reason = choices[0].get("finish_reason")

                    # Handle text content
                    if "content" in delta and delta["content"]:
                        text = delta["content"]
                        content_buffer += text
                        yield AgentResponse(content=text)

                    # Handle tool calls
                    if "tool_calls" in delta:
                        for tc in delta["tool_calls"]:
                            idx = tc.get("index", 0)
                            if idx not in tool_calls_buffer:
                                tool_calls_buffer[idx] = {
                                    "id": tc.get("id", ""),
                                    "name": tc.get("function", {}).get("name", ""),
                                    "input": "",
                                }
                            if "function" in tc and "arguments" in tc["function"]:
                                tool_calls_buffer[idx]["input"] += tc["function"]["arguments"]

                    # Handle finish
                    if finish_reason == "tool_calls":
                        for tool_call in tool_calls_buffer.values():
                            tool_result = await self._handle_tool_call(tool_call)
                            yield AgentResponse(
                                content=f"\n[Tool: {tool_call['name']}]\n{tool_result}\n",
                                tool_calls=[tool_call],
                            )

                    elif finish_reason == "stop":
                        if content_buffer:
                            self._session.add_message("assistant", content_buffer)

                except Exception as e:
                    logger.error(f"Error parsing stream event: {e}")

    def _convert_tools_to_openai_format(self, tools: list[dict]) -> list[dict]:
        """Convert MCP-style tools to OpenAI function format."""
        openai_tools = []
        for tool in tools:
            openai_tool = {
                "type": "function",
                "function": {
                    "name": tool.get("name", ""),
                    "description": tool.get("description", ""),
                    "parameters": tool.get("input_schema", {"type": "object", "properties": {}}),
                },
            }
            openai_tools.append(openai_tool)
        return openai_tools

    async def _handle_tool_call(self, tool_call: dict) -> str:
        """Handle a tool call from DeepSeek.

        Args:
            tool_call: Tool call with id, name, input

        Returns:
            Tool result as string
        """
        import json

        tool_name = tool_call.get("name", "")
        tool_input = tool_call.get("input", "{}")

        # Parse input
        try:
            args = json.loads(tool_input) if isinstance(tool_input, str) else tool_input
        except json.JSONDecodeError:
            args = {}

        # Parse tool name: mcp__skillname__toolname
        parts = tool_name.split("__")
        if len(parts) != 3 or parts[0] != "mcp":
            return f"Error: Invalid tool name format: {tool_name}"

        skill_name = parts[1]
        actual_tool_name = parts[2]

        try:
            result = await self.invoke_skill(skill_name, actual_tool_name, args)
            # Extract text from result
            content = result.get("content", [])
            texts = [c.get("text", "") for c in content if c.get("type") == "text"]
            return "\n".join(texts) if texts else str(result)
        except Exception as e:
            return f"Error invoking tool: {e}"

    async def invoke_skill(
        self,
        skill_name: str,
        tool_name: str,
        args: dict[str, Any],
    ) -> dict[str, Any]:
        """Directly invoke a skill tool.

        Args:
            skill_name: Name of the skill
            tool_name: Name of the tool within the skill
            args: Arguments for the tool

        Returns:
            Tool result dict

        Raises:
            KeyError: If skill not found
            ValueError: If tool not found
        """
        skill = self.registry.get_skill(skill_name)
        return await skill.invoke_tool(tool_name, args)

    def new_session(self) -> None:
        """Start a new conversation session."""
        self._session = Session()

    @property
    def session(self) -> Session:
        """Get current session."""
        return self._session
