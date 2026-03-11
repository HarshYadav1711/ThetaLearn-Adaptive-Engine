"""FastAPI application entrypoint and lifecycle."""

from contextlib import asynccontextmanager

from dotenv import load_dotenv

load_dotenv()
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app import __version__
from app.api.routes import api_router
from app.core.config import settings
from app.db.mongodb import connect_db, close_db
from app.utils.errors import AppError
from app.utils.logging import configure_logging, get_logger

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Startup: configure logging, connect DB. Shutdown: disconnect DB."""
    configure_logging()
    connect_db()
    logger.info("app_started", version=__version__, app_name=settings.app_name)
    yield
    close_db()
    logger.info("app_stopped")


def create_app() -> FastAPI:
    """Build and return the FastAPI application."""
    app = FastAPI(
        title=settings.app_name,
        version=__version__,
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    app.include_router(api_router, prefix="")
    # Mount health at root for common conventions
    from app.api.routes import health
    app.include_router(health.router)

    @app.exception_handler(AppError)
    def handle_app_error(request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": exc.code,
                "message": exc.message,
                "details": exc.details,
            },
        )

    return app


app = create_app()
