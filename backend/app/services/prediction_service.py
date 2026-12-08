"""Prediction service bridging FastAPI to the TensorFlow production model."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict

from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ..config import Settings
from frameworks.tensorflow_model.predict import (
    ModelNotReadyError,
    TensorFlowDiseasePredictor,
)


class PredictionService:
    """Manages TensorFlow production predictor lifecycle (strictly no PyTorch)."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._predictor = TensorFlowDiseasePredictor(
            model_path=settings.model_path,
            class_names_path=settings.class_names_path,
            image_size=settings.image_size,
            confidence_threshold=settings.confidence_threshold,
        )

    def is_model_ready(self) -> bool:
        return self._predictor.is_ready()

    def predict(self, image: Image.Image) -> Dict[str, Any]:
        return self._predictor.predict(
            image=image,
            confidence_threshold=self.settings.confidence_threshold,
        )


__all__ = ["ModelNotReadyError", "PredictionService"]
