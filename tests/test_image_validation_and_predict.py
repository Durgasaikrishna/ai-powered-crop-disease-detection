"""Tests for image upload validation, untrained-model behavior, and prediction API."""

from __future__ import annotations

from fastapi.testclient import TestClient

from tests.conftest import make_test_image_bytes


def test_reject_non_image_file(client: TestClient) -> None:
    response = client.post(
        "/api/predict",
        files={"file": ("notes.txt", b"not an image", "text/plain")},
    )
    assert response.status_code == 400
    assert response.json()["detail"]["code"] == "INVALID_IMAGE_FORMAT"


def test_reject_empty_image_file(client: TestClient) -> None:
    response = client.post(
        "/api/predict",
        files={"file": ("empty.jpg", b"", "image/jpeg")},
    )
    assert response.status_code == 400
    assert response.json()["detail"]["code"] == "EMPTY_FILE"


def test_reject_corrupted_image_bytes(client: TestClient) -> None:
    response = client.post(
        "/api/predict",
        files={"file": ("broken.jpg", b"corrupted-binary-payload", "image/jpeg")},
    )
    assert response.status_code == 400
    assert response.json()["detail"]["code"] == "CORRUPTED_IMAGE"


def test_reject_tiny_image(client: TestClient) -> None:
    tiny_bytes = make_test_image_bytes(width=12, height=12)
    response = client.post(
        "/api/predict",
        files={"file": ("tiny.jpg", tiny_bytes, "image/jpeg")},
    )
    assert response.status_code == 400
    assert response.json()["detail"]["code"] == "IMAGE_TOO_SMALL"


def test_reject_oversized_image(client: TestClient) -> None:
    # test_settings configures max_image_size_mb = 1
    oversized_bytes = b"\xff\xd8\xff" + (b"0" * (1024 * 1024 + 100))
    response = client.post(
        "/api/predict",
        files={"file": ("huge.jpg", oversized_bytes, "image/jpeg")},
    )
    assert response.status_code == 400
    assert response.json()["detail"]["code"] == "IMAGE_TOO_LARGE"


def test_predict_returns_503_when_model_not_trained(client: TestClient) -> None:
    img_bytes = make_test_image_bytes()
    response = client.post(
        "/api/predict",
        files={"file": ("leaf.jpg", img_bytes, "image/jpeg")},
    )
    assert response.status_code == 503
    detail = response.json()["detail"]
    assert detail["code"] == "MODEL_NOT_READY"
    assert detail["message_te"]


def test_predict_success_saves_history_and_returns_advisory(client: TestClient) -> None:
    class StubPredictionService:
        def is_model_ready(self) -> bool:
            return True

        def predict(self, image):
            return {
                "disease_key": "Tomato___Early_blight",
                "crop_name": "Tomato",
                "disease_name": "Early Blight",
                "is_healthy": False,
                "confidence": 0.9123,
                "confidence_percent": 91.23,
                "is_uncertain": False,
                "status": "infected",
                "top_predictions": [
                    {
                        "disease_key": "Tomato___Early_blight",
                        "crop_name": "Tomato",
                        "disease_name": "Early Blight",
                        "is_healthy": False,
                        "confidence": 0.9123,
                        "confidence_percent": 91.23,
                    }
                ],
            }

    client.app.state.prediction_service = StubPredictionService()
    img_bytes = make_test_image_bytes()
    response = client.post(
        "/api/predict",
        files={"file": ("tomato_leaf.jpg", img_bytes, "image/jpeg")},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["crop_name"] == "Tomato"
    assert data["disease_name"] == "Early Blight"
    assert data["status"] == "infected"
    assert data["confidence_percent"] == 91.23
    assert data["detection_id"] is not None
    assert data["advisory"] is not None
    assert len(data["advisory"]["symptoms"]["en"]) > 0
    assert len(data["advisory"]["symptoms"]["te"]) > 0

    history_res = client.get("/api/history")
    assert history_res.status_code == 200
    history_data = history_res.json()
    assert history_data["total"] == 1
    assert history_data["records"][0]["disease_key"] == "Tomato___Early_blight"


def test_predict_uncertain_image_does_not_fabricate_confirmed_record(
    client: TestClient,
) -> None:
    class UncertainStubService:
        def is_model_ready(self) -> bool:
            return True

        def predict(self, image):
            return {
                "disease_key": "Corn___Common_rust",
                "crop_name": "Corn",
                "disease_name": "Common Rust",
                "is_healthy": False,
                "confidence": 0.34,
                "confidence_percent": 34.0,
                "is_uncertain": True,
                "status": "uncertain",
                "top_predictions": [],
            }

    client.app.state.prediction_service = UncertainStubService()
    img_bytes = make_test_image_bytes()
    response = client.post(
        "/api/predict",
        files={"file": ("unclear.jpg", img_bytes, "image/jpeg")},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "uncertain"
    assert data["is_uncertain"] is True
    assert data["detection_id"] is None
    assert "unclear" in data["message"].lower()
    assert data["message_te"]
