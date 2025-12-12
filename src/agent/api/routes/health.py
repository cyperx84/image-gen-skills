"""Health check endpoints."""

from fastapi import APIRouter

from agent import __version__
from agent.api.models import HealthResponse
from agent.skills.registry import SkillRegistry

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint.

    Returns basic health status and loaded skill count.
    """
    registry = SkillRegistry.get_instance()
    return HealthResponse(
        status="ok",
        version=__version__,
        skills_loaded=len(registry),
    )


@router.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "name": "Agent API",
        "version": __version__,
        "docs": "/docs",
    }
