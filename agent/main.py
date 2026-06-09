"""FastAPI application entry point for the Orbyt Flow agent service."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.chat import router as chat_router
from api.chats import router as chats_router
from core.config import get_settings
from core import database
from core import redis as redis_module


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage startup and shutdown of shared connections."""

    await database.connect()
    await redis_module.connect()
    yield
    await redis_module.disconnect()
    await database.disconnect()


def create_app() -> FastAPI:
    """Build and configure the FastAPI application."""

    logging.basicConfig(level=logging.INFO)
    settings = get_settings()

    app = FastAPI(
        title="Orbyt Flow Agent",
        description="Agent service for workflow generation and chat",
        version="0.1.0",
        lifespan=lifespan,
        debug=settings.app_debug,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(chat_router)
    app.include_router(chats_router)

    @app.get("/health")
    async def health() -> dict[str, str]:
        """Health check endpoint."""

        return {"status": "ok"}

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    settings = get_settings()
    uvicorn.run(
        "main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.app_debug,
    )
