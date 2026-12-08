"""Pytest fixtures and helpers for backend, auth, database, and AI pipeline tests."""

from __future__ import annotations

import io
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"

for p in (str(PROJECT_ROOT), str(BACKEND_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from backend.app.config import Settings
from backend.app.main import create_app


def make_test_image_bytes(
    width: int = 224,
    height: int = 224,
    color: tuple[int, int, int] = (45, 140, 60),
    image_format: str = "JPEG",
) -> bytes:
    """Create valid in-memory image bytes using Pillow."""
    img = Image.new("RGB", (width, height), color=color)
    buf = io.BytesIO()
    img.save(buf, format=image_format)
    return buf.getvalue()


@pytest.fixture()
def test_settings(tmp_path: Path) -> Settings:
    """Provide isolated temporary paths for DB, uploads, and missing model files."""
    return Settings(
        app_name="Test Crop Disease API",
        app_env="test",
        host="127.0.0.1",
        port=8000,
        allowed_origins=["http://localhost:5173"],
        model_path=tmp_path / "models" / "crop_disease_model.keras",
        class_names_path=tmp_path / "models" / "class_names.json",
        db_path=tmp_path / "data" / "test_crop.db",
        advisory_dir=PROJECT_ROOT / "advisory_data",
        upload_dir=tmp_path / "uploads",
        max_image_size_mb=1,
        image_size=224,
        confidence_threshold=0.60,
    )


@pytest.fixture()
def unauthenticated_client(test_settings: Settings) -> TestClient:
    """Create an unauthenticated FastAPI TestClient wired to isolated test settings."""
    app = create_app(settings_override=test_settings)
    with TestClient(app) as raw_client:
        yield raw_client


@pytest.fixture()
def client(unauthenticated_client: TestClient) -> TestClient:
    """Create an authenticated FastAPI TestClient with a registered test farmer."""
    res = unauthenticated_client.post(
        "/api/auth/register",
        json={
            "full_name": "Test Farmer",
            "email": "test.farmer@gmail.com",
            "country_code": "+91",
            "mobile_number": "9876543210",
            "password": "StrongPassword123",
            "remember_me": True,
        },
    )
    assert res.status_code == 201
    token = res.json()["token"]
    unauthenticated_client.headers.update({"Authorization": f"Bearer {token}"})
    return unauthenticated_client
