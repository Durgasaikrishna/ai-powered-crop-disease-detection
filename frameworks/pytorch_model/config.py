"""Configuration for the experimental PyTorch crop disease classifier."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class PyTorchConfig:
    """Hyperparameters and filesystem paths for experimental PyTorch runs."""

    dataset_dir: Path = PROJECT_ROOT / "datasets" / "processed"
    model_path: Path = PROJECT_ROOT / "models" / "pytorch" / "crop_disease_resnet18.pth"
    class_names_path: Path = PROJECT_ROOT / "models" / "pytorch" / "class_names.json"
    evaluation_report_path: Path = (
        PROJECT_ROOT / "models" / "pytorch" / "evaluation_report.json"
    )
    image_size: int = 224
    batch_size: int = 32
    epochs: int = 12
    learning_rate: float = 3e-4
    num_workers: int = 2
    seed: int = 42
