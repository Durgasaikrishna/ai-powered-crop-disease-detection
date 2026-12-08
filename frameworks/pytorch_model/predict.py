"""Standalone PyTorch experimental inference script (not used by FastAPI)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import torch
from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from frameworks.pytorch_model.config import PyTorchConfig
from frameworks.pytorch_model.dataset import build_transforms
from frameworks.pytorch_model.model import CropDiseaseResNet18


def predict_image(image_path: Path, config: PyTorchConfig) -> dict:
    """Run single-image inference using the experimental PyTorch checkpoint."""
    if not config.model_path.exists():
        raise FileNotFoundError(
            f"PyTorch model not found at {config.model_path}. "
            "Train it first via `python frameworks/pytorch_model/train.py`."
        )

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    checkpoint = torch.load(config.model_path, map_location=device)
    class_names = list(checkpoint["class_names"])
    image_size = int(checkpoint.get("image_size", config.image_size))

    model = CropDiseaseResNet18(num_classes=len(class_names), pretrained=False).to(device)
    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()

    transform = build_transforms(image_size=image_size)["eval"]
    with Image.open(image_path) as img:
        tensor = transform(img.convert("RGB")).unsqueeze(0).to(device)

    with torch.no_grad():
        probs = torch.softmax(model(tensor), dim=1)[0].cpu()
        best_prob, best_idx = torch.max(probs, dim=0)

    return {
        "framework": "pytorch_experimental",
        "disease_key": class_names[int(best_idx)],
        "confidence": round(float(best_prob.item()), 4),
        "confidence_percent": round(float(best_prob.item()) * 100.0, 2),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Experimental PyTorch leaf prediction.")
    parser.add_argument("image_path", type=Path, help="Path to leaf image.")
    args = parser.parse_args()
    result = predict_image(args.image_path, PyTorchConfig())
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
