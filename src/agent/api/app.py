"""FastAPI application for Agent HTTP API."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agent.api.routes import health, query, skills
from agent.api.websocket import router as websocket_router
from agent.skills.registry import SkillRegistry


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup: Load skills
    registry = SkillRegistry.get_instance()
    registry.load_skills()

    yield

    # Shutdown: cleanup (if needed)


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""
    app = FastAPI(
        title="Agent API",
        description="""
AI Agent API with extensible skill system.

## Features

- **Natural Language Queries**: Send prompts and get streaming AI responses
- **Skill System**: Extensible tools for image generation, and more
- **Real-time Streaming**: SSE and WebSocket support for live responses

## Endpoints

- `POST /query`: Natural language query with streaming response
- `GET /skills`: List available skills
- `POST /skills/{name}/invoke`: Direct skill invocation
- `WebSocket /ws`: Real-time bidirectional communication
        """,
        version="1.0.0",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # CORS middleware for browser-based clients
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(health.router, tags=["health"])
    app.include_router(query.router, tags=["query"])
    app.include_router(skills.router, prefix="/skills", tags=["skills"])
    app.include_router(websocket_router, tags=["websocket"])

    return app


# Create app instance
app = create_app()
