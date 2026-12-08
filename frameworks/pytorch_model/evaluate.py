"""Evaluation script for the experimental PyTorch crop disease model."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List

import numpy as np
import torch

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from frameworks.pytorch_model.config import PyTorchConfig
from frameworks.pytorch_model.dataset import create_dataloaders
from frameworks.pytorch_model.model import CropDiseaseResNet18


def evaluate_pytorch_model(config: PyTorchConfig) -> dict:
    """Evaluate saved PyTorch checkpoint on the test split."""
    if not config.model_path.exists():
        raise FileNotFoundError(
            f"PyTorch checkpoint not found at {config.model_path}. Run train.py first."
        )

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    checkpoint = torch.load(config.model_path, map_location=device)
    class_names: List[str] = list(checkpoint["class_names"])

    loaders, dataset_classes = create_dataloaders(
        dataset_dir=config.dataset_dir,
        image_size=checkpoint.get("image_size", config.image_size),
        batch_size=config.batch_size,
        num_workers=config.num_workers,
    )
    if class_names != dataset_classes:
        raise ValueError("Saved PyTorch class_names do not match test dataset classes.")

    model = CropDiseaseResNet18(num_classes=len(class_names), pretrained=False).to(device)
    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()

    y_true: List[int] = []
    y_pred: List[int] = []
    with torch.no_grad():
        for images, labels in loaders["test"]:
            logits = model(images.to(device))
            preds = logits.argmax(dim=1).cpu().tolist()
            y_pred.extend(preds)
            y_true.extend(labels.tolist())

    y_true_arr = np.array(y_true)
    y_pred_arr = np.array(y_pred)
    overall_acc = float((y_true_arr == y_pred_arr).mean()) if len(y_true_arr) > 0 else 0.0

    per_class = {}
    for idx, name in enumerate(class_names):
        tp = int(((y_true_arr == idx) & (y_pred_arr == idx)).sum())
        fp = int(((y_true_arr != idx) & (y_pred_arr == idx)).sum())
        fn = int(((y_true_arr == idx) & (y_pred_arr != idx)).sum())
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        per_class[name] = {
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "support": int((y_true_arr == idx).sum()),
        }

    report = {
        "overall_accuracy": round(overall_acc, 4),
        "total_samples": int(len(y_true_arr)),
        "per_class": per_class,
    }
    config.evaluation_report_path.parent.mkdir(parents=True, exist_ok=True)
    with config.evaluation_report_path.open("w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)

    print(f"[PyTorch EVAL] Test Accuracy: {overall_acc:.4f}")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate experimental PyTorch model.")
    parser.add_argument("--dataset-dir", type=Path, default=PyTorchConfig().dataset_dir)
    args = parser.parse_args()
    evaluate_pytorch_model(PyTorchConfig(dataset_dir=args.dataset_dir))


if __name__ == "__main__":
    main()
