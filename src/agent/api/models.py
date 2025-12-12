"""Pydantic models for API requests and responses."""

from typing import Any, Optional

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    """Request body for /query endpoint."""

    prompt: str = Field(..., description="Natural language prompt")
    skills: Optional[list[str]] = Field(
        None, description="List of skills to enable (None = all)"
    )
    stream: bool = Field(True, description="Whether to stream the response")
    system_prompt: Optional[str] = Field(
        None, description="Custom system prompt override"
    )


class QueryResponse(BaseModel):
    """Response for non-streaming /query endpoint."""

    content: str = Field(..., description="Response content")
    done: bool = Field(True, description="Whether response is complete")
    metadata: dict[str, Any] = Field(default_factory=dict)


class StreamEvent(BaseModel):
    """Server-sent event for streaming responses."""

    content: str = Field("", description="Content chunk")
    done: bool = Field(False, description="Whether response is complete")
    tool_call: Optional[dict] = Field(None, description="Tool call info if applicable")


class SkillInfo(BaseModel):
    """Information about a skill."""

    name: str
    description: str
    version: str
    tools: list[str]


class ToolInfo(BaseModel):
    """Information about a tool."""

    name: str
    description: str
    input_schema: dict[str, Any]


class InvokeRequest(BaseModel):
    """Request body for skill invocation."""

    tool: str = Field(..., description="Tool name to invoke")
    args: dict[str, Any] = Field(default_factory=dict, description="Tool arguments")


class InvokeResponse(BaseModel):
    """Response from skill invocation."""

    result: dict[str, Any] = Field(..., description="Tool result")
    is_error: bool = Field(False, description="Whether an error occurred")


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = "ok"
    version: str
    skills_loaded: int


class ErrorResponse(BaseModel):
    """Error response."""

    error: str
    detail: Optional[str] = None
