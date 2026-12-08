"""Tests for agricultural advisory JSON integrity and API endpoints."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ADVISORY_DIR = PROJECT_ROOT / "advisory_data"


def test_advisory_json_files_are_complete_and_bilingual() -> None:
    diseases = json.loads((ADVISORY_DIR / "diseases.json").read_text(encoding="utf-8"))["diseases"]
    symptoms = json.loads((ADVISORY_DIR / "symptoms.json").read_text(encoding="utf-8"))["symptoms"]
    prevention = json.loads((ADVISORY_DIR / "prevention.json").read_text(encoding="utf-8"))["prevention"]
    treatments = json.loads((ADVISORY_DIR / "treatments.json").read_text(encoding="utf-8"))["treatments"]
    crops = json.loads((ADVISORY_DIR / "crops.json").read_text(encoding="utf-8"))["crops"]

    for expected_crop in ("Tomato", "Potato", "Corn", "Rice", "Apple", "Grape"):
        assert expected_crop in crops
        assert crops[expected_crop]["name_te"]

    for key, info in diseases.items():
        assert info["summary"]
        assert info["summary_te"]
        assert key in symptoms and symptoms[key]["en"] and symptoms[key]["te"]
        assert key in prevention and prevention[key]["en"] and prevention[key]["te"]
        assert key in treatments and treatments[key]["en"] and treatments[key]["te"]


def test_general_advisory_endpoint(client: TestClient) -> None:
    response = client.get("/api/advisory")
    assert response.status_code == 200
    data = response.json()
    assert "Tomato" in data["crops"]
    assert "Rice" in data["crops"]
    assert len(data["supported_diseases"]) >= 20
    assert data["disclaimer"]["en"]
    assert data["disclaimer"]["te"]


def test_disease_advisory_lookup_variants(client: TestClient) -> None:
    res_canonical = client.get("/api/advisory/Tomato___Early_blight")
    assert res_canonical.status_code == 200
    payload = res_canonical.json()
    assert payload["crop_name"] == "Tomato"
    assert len(payload["causes"]["en"]) > 0
    assert len(payload["organic_treatments"]["en"]) > 0
    assert len(payload["chemical_options"]["en"]) > 0
    assert len(payload["fertilizer_irrigation"]["en"]) > 0

    res_friendly = client.get("/api/advisory/Rice%20Brown%20Spot")
    assert res_friendly.status_code == 200
    assert res_friendly.json()["disease_key"] == "Rice___Brown_spot"


def test_disease_advisory_not_found(client: TestClient) -> None:
    response = client.get("/api/advisory/NonExistentDisease123")
    assert response.status_code == 404
    assert response.json()["detail"]["code"] == "ADVISORY_NOT_FOUND"
