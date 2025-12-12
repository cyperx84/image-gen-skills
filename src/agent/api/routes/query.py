"""Query endpoint with streaming support."""

import json

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from sse_starlette.sse import EventSourceResponse

from agent.api.models import QueryRequest, QueryResponse
from agent.core.agent import Agent

router = APIRouter()


@router.post("/query")
async def query_agent(request: QueryRequest):
    """Submit a natural language query to the agent.

    Supports both streaming (SSE) and non-streaming responses.

    **Streaming (default)**:
    Returns Server-Sent Events with incremental content updates.

    **Non-streaming**:
    Set `stream: false` to get complete response in single JSON response.

    Example:
        ```bash
        # Streaming
        curl -N -X POST http://localhost:8080/query \\
            -H "Content-Type: application/json" \\
            -d '{"prompt": "Generate an image of a sunset"}'

        # Non-streaming
        curl -X POST http://localhost:8080/query \\
            -H "Content-Type: application/json" \\
            -d '{"prompt": "List available skills", "stream": false}'
        ```
    """
    agent = Agent(skills=request.skills, system_prompt=request.system_prompt)

    if request.stream:
        return EventSourceResponse(
            _stream_response(agent, request.prompt),
            media_type="text/event-stream",
        )
    else:
        # Collect full response
        content = ""
        async for response in agent.query(request.prompt, stream=True):
            content += response.content

        return QueryResponse(content=content, done=True)


async def _stream_response(agent: Agent, prompt: str):
    """Generator for SSE streaming responses."""
    try:
        async for response in agent.query(prompt, stream=True):
            event_data = {
                "content": response.content,
                "done": False,
            }

            if response.tool_calls:
                event_data["tool_calls"] = response.tool_calls

            yield {
                "event": "message",
                "data": json.dumps(event_data),
            }

        # Send completion event
        yield {
            "event": "message",
            "data": json.dumps({"content": "", "done": True}),
        }

    except Exception as e:
        yield {
            "event": "error",
            "data": json.dumps({"error": str(e)}),
        }
