"""FastAPI application entrypoint for AI Crop Disease Detection & Advisory."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .config import Settings, get_settings
from .database import init_db
from .routes import advisory, auth, health, history, predict, products
from .services.advisory_service import AdvisoryService
from .services.prediction_service import PredictionService


def create_app(settings_override: Settings | None = None) -> FastAPI:
    """Application factory configured via environment variables or test overrides."""
    settings = settings_override or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        init_db(app.state.settings.db_path)
        app.state.settings.upload_dir.mkdir(parents=True, exist_ok=True)
        yield

    app = FastAPI(
        title=settings.app_name,
        description=(
            "Farmer-friendly AI crop leaf disease detection API powered by TensorFlow "
            "with English & Telugu agricultural advisory."
        ),
        version="1.0.0",
        lifespan=lifespan,
    )

    app.state.settings = settings
    app.state.advisory_service = AdvisoryService(settings.advisory_dir)
    app.state.prediction_service = PredictionService(settings)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    app.mount(
        "/uploads",
        StaticFiles(directory=str(settings.upload_dir)),
        name="uploads",
    )

    app.include_router(health.router, prefix="/api")
    app.include_router(auth.router, prefix="/api")
    app.include_router(predict.router, prefix="/api")
    app.include_router(advisory.router, prefix="/api")
    app.include_router(history.router, prefix="/api")
    app.include_router(products.router, prefix="/api")

    @app.get("/")
    def root():
        return {
            "app": settings.app_name,
            "docs_url": "/docs",
            "health_url": "/api/health",
        }

    return app


app = create_app()
