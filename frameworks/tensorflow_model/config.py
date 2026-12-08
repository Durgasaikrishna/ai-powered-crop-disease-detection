"""Configuration constants for the TensorFlow crop disease model."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SUPPORTED_CROPS = ("Tomato", "Potato", "Corn", "Rice", "Apple", "Grape")


@dataclass(frozen=True)
class TensorFlowConfig:
    """Hyperparameters and filesystem paths for TensorFlow training & inference."""

    dataset_dir: Path = Path(
        os.getenv("DATASET_PROCESSED_DIR", PROJECT_ROOT / "datasets" / "processed")
    )
    model_path: Path = Path(
        os.getenv("MODEL_PATH", PROJECT_ROOT / "models" / "tensorflow" / "crop_disease_model.keras")
    )
    class_names_path: Path = Path(
        os.getenv("CLASS_NAMES_PATH", PROJECT_ROOT / "models" / "tensorflow" / "class_names.json")
    )
    metrics_path: Path = PROJECT_ROOT / "models" / "tensorflow" / "training_metrics.json"
    evaluation_report_path: Path = (
        PROJECT_ROOT / "models" / "tensorflow" / "evaluation_report.json"
    )
    image_size: int = int(os.getenv("IMAGE_SIZE", "224"))
    batch_size: int = 32
    epochs: int = 15
    fine_tune_epochs: int = 5
    learning_rate: float = 1e-3
    fine_tune_learning_rate: float = 1e-4
    confidence_threshold: float = float(os.getenv("CONFIDENCE_THRESHOLD", "0.60"))
    seed: int = 42
