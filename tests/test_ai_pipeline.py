"""Tests for AI preprocessing, model-not-ready guards, and dataset splitting."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from datasets.prepare_dataset import prepare_dataset, resolve_canonical_class
from frameworks.tensorflow_model.predict import (
    ModelNotReadyError,
    TensorFlowDiseasePredictor,
    parse_class_label,
)


def test_parse_class_label() -> None:
    crop, disease, is_healthy = parse_class_label("Tomato___Early_blight")
    assert crop == "Tomato"
    assert disease == "Early blight"
    assert is_healthy is False

    crop2, disease2, is_healthy2 = parse_class_label("Rice___healthy")
    assert crop2 == "Rice"
    assert disease2 == "Healthy"
    assert is_healthy2 is True


def test_tensorflow_predictor_raises_when_model_missing(tmp_path: Path) -> None:
    predictor = TensorFlowDiseasePredictor(
        model_path=tmp_path / "missing.keras",
        class_names_path=tmp_path / "missing.json",
    )
    assert predictor.is_ready() is False

    img = Image.new("RGB", (300, 300), color=(30, 120, 40))
    batch = predictor.preprocess_image(img)
    assert batch.shape == (1, 224, 224, 3)
    assert batch.dtype == np.float32
    assert float(batch.min()) >= 0.0 and float(batch.max()) <= 1.0

    with pytest.raises(ModelNotReadyError):
        predictor.predict(img)


def test_dataset_preparation_maps_and_splits(tmp_path: Path) -> None:
    assert resolve_canonical_class("Corn_(maize)___Common_rust_") == "Corn___Common_rust"
    assert resolve_canonical_class("Brown_spot") == "Rice___Brown_spot"
    assert resolve_canonical_class("Unsupported_Crop___Rust") is None

    raw_dir = tmp_path / "raw"
    out_dir = tmp_path / "processed"
    tomato_dir = raw_dir / "Tomato___Early_blight"
    tomato_dir.mkdir(parents=True)

    for i in range(10):
        img = Image.new("RGB", (64, 64), color=(i * 20, 100, 40))
        img.save(tomato_dir / f"leaf_{i}.jpg")

    prepare_dataset(raw_dir=raw_dir, output_dir=out_dir)

    train_files = list((out_dir / "train" / "Tomato___Early_blight").glob("*.jpg"))
    val_files = list((out_dir / "val" / "Tomato___Early_blight").glob("*.jpg"))
    test_files = list((out_dir / "test" / "Tomato___Early_blight").glob("*.jpg"))
    assert len(train_files) + len(val_files) + len(test_files) == 10
    assert len(train_files) > 0 and len(val_files) > 0 and len(test_files) > 0
