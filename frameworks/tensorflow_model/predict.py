"""Production TensorFlow inference module used by the FastAPI backend.

Never fabricates predictions: if the trained TensorFlow model or class label
mapping is missing, ``ModelNotReadyError`` is raised explicitly.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
from PIL import Image


class ModelNotReadyError(RuntimeError):
    """Raised when the trained TensorFlow model or class map is unavailable."""


def parse_class_label(raw_label: str) -> Tuple[str, str, bool]:
    """Parse canonical label like ``Tomato___Early_blight`` into readable parts.

    Returns:
        (crop_name, readable_disease_name, is_healthy)
    """
    if "___" in raw_label:
        crop_part, disease_part = raw_label.split("___", 1)
    else:
        crop_part, disease_part = "Unknown", raw_label

    crop_name = crop_part.replace("_", " ").strip()
    is_healthy = disease_part.strip().lower() == "healthy"
    if is_healthy:
        disease_name = "Healthy"
    else:
        disease_name = disease_part.replace("_", " ").strip()
    return crop_name, disease_name, is_healthy


class TensorFlowDiseasePredictor:
    """Lazy-loading TensorFlow predictor for crop leaf disease classification."""

    def __init__(
        self,
        model_path: Path,
        class_names_path: Path,
        image_size: int = 224,
        confidence_threshold: float = 0.60,
    ) -> None:
        self.model_path = Path(model_path)
        self.class_names_path = Path(class_names_path)
        self.image_size = image_size
        self.confidence_threshold = confidence_threshold
        self._model: Any = None
        self._class_names: List[str] | None = None

    def is_ready(self) -> bool:
        """Return True only if both trained model and class mapping exist on disk."""
        return self.model_path.is_file() and self.class_names_path.is_file()

    def load(self) -> None:
        """Load TensorFlow model and class names into memory."""
        if not self.is_ready():
            raise ModelNotReadyError(
                f"Trained TensorFlow model not found at '{self.model_path}' "
                f"or class map missing at '{self.class_names_path}'. "
                "Please train the model using `python frameworks/tensorflow_model/train.py`."
            )

        if self._class_names is None:
            with self.class_names_path.open("r", encoding="utf-8") as fh:
                loaded_names = json.load(fh)
            if not isinstance(loaded_names, list) or not loaded_names:
                raise ModelNotReadyError(
                    f"Invalid or empty class_names.json at '{self.class_names_path}'."
                )
            self._class_names = [str(name) for name in loaded_names]

        if self._model is None:
            import tensorflow as tf  # Lazy import so lightweight checks stay fast

            self._model = tf.keras.models.load_model(self.model_path)

    def preprocess_image(self, image: Image.Image) -> np.ndarray:
        """Resize to (image_size, image_size), convert to RGB, and normalize to [0, 1]."""
        rgb_image = image.convert("RGB")
        resized = rgb_image.resize(
            (self.image_size, self.image_size), Image.Resampling.BILINEAR
        )
        array = np.asarray(resized, dtype=np.float32) / 255.0
        return np.expand_dims(array, axis=0)

    def predict(
        self,
        image: Image.Image,
        confidence_threshold: float | None = None,
    ) -> Dict[str, Any]:
        """Run TensorFlow inference on a PIL image and return structured results."""
        self.load()
        assert self._class_names is not None
        assert self._model is not None

        threshold = (
            confidence_threshold
            if confidence_threshold is not None
            else self.confidence_threshold
        )
        batch = self.preprocess_image(image)
        probabilities = self._model.predict(batch, verbose=0)[0]
        probabilities = np.asarray(probabilities, dtype=np.float64)

        if len(probabilities) != len(self._class_names):
            raise RuntimeError(
                f"Model output dimension ({len(probabilities)}) does not match "
                f"class_names count ({len(self._class_names)})."
            )

        top_indices = np.argsort(probabilities)[::-1][:3]
        best_idx = int(top_indices[0])
        best_prob = float(probabilities[best_idx])
        best_label = self._class_names[best_idx]
        crop_name, disease_name, is_healthy = parse_class_label(best_label)

        top_predictions = []
        for idx in top_indices:
            label = self._class_names[int(idx)]
            c_name, d_name, healthy_flag = parse_class_label(label)
            top_predictions.append(
                {
                    "disease_key": label,
                    "crop_name": c_name,
                    "disease_name": d_name,
                    "is_healthy": healthy_flag,
                    "confidence": round(float(probabilities[int(idx)]), 4),
                    "confidence_percent": round(float(probabilities[int(idx)]) * 100.0, 2),
                }
            )

        is_uncertain = best_prob < threshold
        return {
            "disease_key": best_label,
            "crop_name": crop_name,
            "disease_name": disease_name,
            "is_healthy": is_healthy,
            "confidence": round(best_prob, 4),
            "confidence_percent": round(best_prob * 100.0, 2),
            "is_uncertain": is_uncertain,
            "status": "uncertain" if is_uncertain else ("healthy" if is_healthy else "infected"),
            "top_predictions": top_predictions,
        }
