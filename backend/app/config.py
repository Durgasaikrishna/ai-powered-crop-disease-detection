"""Environment-driven configuration for the FastAPI backend."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import List

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = Path(__file__).resolve().parents[1]

# Load backend/.env first if it exists, then root .env without overriding already-set env vars
load_dotenv(BACKEND_DIR / ".env", override=False)
load_dotenv(PROJECT_ROOT / ".env", override=False)


def _resolve_path(raw_value: str, default_rel: str) -> Path:
    value = raw_value.strip() if raw_value else default_rel
    candidate = Path(value)
    if candidate.is_absolute():
        return candidate
    return (PROJECT_ROOT / candidate).resolve()


@dataclass
class Settings:
    """Application settings loaded from environment variables."""

    app_name: str
    app_env: str
    host: str
    port: int
    allowed_origins: List[str]
    model_path: Path
    class_names_path: Path
    db_path: Path
    advisory_dir: Path
    upload_dir: Path
    max_image_size_mb: int
    image_size: int
    confidence_threshold: float

    @property
    def max_image_bytes(self) -> int:
        return self.max_image_size_mb * 1024 * 1024


def get_settings() -> Settings:
    """Build a fresh Settings object from current environment variables."""
    origins_raw = os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000",
    )
    allowed_origins = [origin.strip() for origin in origins_raw.split(",") if origin.strip()]

    return Settings(
        app_name=os.getenv("APP_NAME", "AI Crop Disease Detection API"),
        app_env=os.getenv("APP_ENV", "development"),
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "8000")),
        allowed_origins=allowed_origins,
        model_path=_resolve_path(
            os.getenv("MODEL_PATH", ""), "models/tensorflow/crop_disease_model.keras"
        ),
        class_names_path=_resolve_path(
            os.getenv("CLASS_NAMES_PATH", ""), "models/tensorflow/class_names.json"
        ),
        db_path=_resolve_path(os.getenv("DB_PATH", ""), "backend/data/crop_disease.db"),
        advisory_dir=_resolve_path(os.getenv("ADVISORY_DIR", ""), "advisory_data"),
        upload_dir=_resolve_path(os.getenv("UPLOAD_DIR", ""), "backend/uploads"),
        max_image_size_mb=int(os.getenv("MAX_IMAGE_SIZE_MB", "10")),
        image_size=int(os.getenv("IMAGE_SIZE", "224")),
        confidence_threshold=float(os.getenv("CONFIDENCE_THRESHOLD", "0.60")),
    )
