"""CLI verification script to test the trained TensorFlow model on a leaf image."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from frameworks.tensorflow_model.config import TensorFlowConfig
from frameworks.tensorflow_model.predict import (
    ModelNotReadyError,
    TensorFlowDiseasePredictor,
)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run single-image verification with the trained TensorFlow model."
    )
    parser.add_argument("image_path", type=Path, help="Path to a crop leaf image.")
    args = parser.parse_args()

    if not args.image_path.exists():
        print(f"[ERROR] Image file not found: {args.image_path}")
        sys.exit(1)

    cfg = TensorFlowConfig()
    predictor = TensorFlowDiseasePredictor(
        model_path=cfg.model_path,
        class_names_path=cfg.class_names_path,
        image_size=cfg.image_size,
        confidence_threshold=cfg.confidence_threshold,
    )

    try:
        with Image.open(args.image_path) as img:
            result = predictor.predict(img)
        print(json.dumps(result, indent=2))
    except ModelNotReadyError as exc:
        print(f"[MODEL NOT READY] {exc}")
        sys.exit(2)


if __name__ == "__main__":
    main()
