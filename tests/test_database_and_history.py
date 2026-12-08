"""Tests for SQLite database persistence and /api/history endpoint."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.database import get_detection_by_id, get_history, init_db, save_detection


def test_sqlite_save_and_query(tmp_path: Path) -> None:
    db_path = tmp_path / "history_unit.db"
    init_db(db_path)

    first = save_detection(
        db_path,
        crop_name="Rice",
        disease_name="Brown Spot",
        disease_key="Rice___Brown_spot",
        status="infected",
        confidence=0.88,
        image_filename="rice1.jpg",
    )
    second = save_detection(
        db_path,
        crop_name="Potato",
        disease_name="Healthy",
        disease_key="Potato___healthy",
        status="healthy",
        confidence=0.96,
        image_filename="potato1.jpg",
    )

    rows = get_history(db_path)
    assert len(rows) == 2
    # Ordered newest first
    assert rows[0]["id"] == second["id"]
    assert rows[1]["id"] == first["id"]

    fetched = get_detection_by_id(db_path, first["id"])
    assert fetched is not None
    assert fetched["crop_name"] == "Rice"
    assert fetched["confidence_percent"] == 88.0


def test_history_endpoint_returns_saved_records(
    client: TestClient, test_settings
) -> None:
    save_detection(
        test_settings.db_path,
        crop_name="Corn",
        disease_name="Common Rust",
        disease_key="Corn___Common_rust",
        status="infected",
        confidence=0.845,
        image_filename="corn.jpg",
    )

    response = client.get("/api/history")
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 1
    assert payload["records"][0]["crop_name"] == "Corn"
    assert payload["records"][0]["confidence_percent"] == 84.5


def test_history_search_filter_stats_pdf_and_delete(
    client: TestClient, test_settings
) -> None:
    rec1 = save_detection(
        test_settings.db_path,
        crop_name="Tomato",
        disease_name="Early Blight",
        disease_key="Tomato___Early_blight",
        status="infected",
        confidence=0.91,
        image_filename="tomato.jpg",
    )
    rec2 = save_detection(
        test_settings.db_path,
        crop_name="Rice",
        disease_name="Healthy",
        disease_key="Rice___healthy",
        status="healthy",
        confidence=0.98,
        image_filename="rice.jpg",
    )

    # Stats endpoint
    stats_res = client.get("/api/stats")
    assert stats_res.status_code == 200
    stats = stats_res.json()
    assert stats["total_scans"] == 2
    assert stats["healthy_count"] == 1
    assert stats["infected_count"] == 1

    # Search & status filters
    filtered = client.get("/api/history?search=tomato&status=infected")
    assert filtered.status_code == 200
    assert filtered.json()["total"] == 1
    assert filtered.json()["records"][0]["id"] == rec1["id"]

    # Single detail endpoint
    detail = client.get(f"/api/history/{rec1['id']}")
    assert detail.status_code == 200
    assert detail.json()["record"]["crop_name"] == "Tomato"
    assert detail.json()["advisory"] is not None

    # Single & bulk PDF exports
    pdf_one = client.get(f"/api/history/{rec1['id']}/pdf")
    assert pdf_one.status_code == 200
    assert pdf_one.headers["content-type"] == "application/pdf"
    assert pdf_one.content.startswith(b"%PDF-1.4")

    pdf_all = client.get("/api/history/export/pdf")
    assert pdf_all.status_code == 200
    assert pdf_all.headers["content-type"] == "application/pdf"
    assert pdf_all.content.startswith(b"%PDF-1.4")

    # Delete single record
    del_one = client.delete(f"/api/history/{rec1['id']}")
    assert del_one.status_code == 200
    assert client.get("/api/history").json()["total"] == 1

    # Clear remaining history
    del_all = client.delete("/api/history")
    assert del_all.status_code == 200
    assert del_all.json()["deleted_count"] == 1
    assert client.get("/api/history").json()["total"] == 0
    assert rec2["id"] is not None
