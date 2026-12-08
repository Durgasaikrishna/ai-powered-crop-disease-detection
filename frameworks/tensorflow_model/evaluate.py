"""Evaluation script for the trained TensorFlow crop disease model."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import tensorflow as tf

from frameworks.tensorflow_model.config import TensorFlowConfig
from frameworks.tensorflow_model.dataset import load_split_datasets


def compute_classification_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    class_names: List[str],
) -> Dict[str, object]:
    """Compute overall accuracy, per-class precision/recall/F1, and confusion matrix."""
    num_classes = len(class_names)
    confusion = np.zeros((num_classes, num_classes), dtype=int)
    for t, p in zip(y_true, y_pred):
        confusion[int(t), int(p)] += 1

    per_class = {}
    for idx, name in enumerate(class_names):
        tp = int(confusion[idx, idx])
        fp = int(confusion[:, idx].sum() - tp)
        fn = int(confusion[idx, :].sum() - tp)
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (
            (2 * precision * recall / (precision + recall))
            if (precision + recall) > 0
            else 0.0
        )
        per_class[name] = {
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1_score": round(f1, 4),
            "support": int(confusion[idx, :].sum()),
        }

    overall_accuracy = float((y_true == y_pred).mean()) if len(y_true) > 0 else 0.0
    return {
        "overall_accuracy": round(overall_accuracy, 4),
        "total_samples": int(len(y_true)),
        "per_class": per_class,
        "confusion_matrix": confusion.tolist(),
    }


def evaluate_model(config: TensorFlowConfig) -> Dict[str, object]:
    """Load the saved TensorFlow model and evaluate on the test dataset split."""
    if not config.model_path.exists():
        raise FileNotFoundError(
            f"Trained TensorFlow model not found at {config.model_path}. Run train.py first."
        )
    if not config.class_names_path.exists():
        raise FileNotFoundError(
            f"Class names file not found at {config.class_names_path}. Run train.py first."
        )

    with config.class_names_path.open("r", encoding="utf-8") as fh:
        saved_classes: List[str] = json.load(fh)

    datasets, dataset_classes = load_split_datasets(
        dataset_dir=config.dataset_dir,
        image_size=config.image_size,
        batch_size=config.batch_size,
        seed=config.seed,
    )
    if saved_classes != dataset_classes:
        raise ValueError(
            "Mismatch between saved class_names.json and test dataset classes."
        )

    model = tf.keras.models.load_model(config.model_path)
    y_true_list: List[int] = []
    y_pred_list: List[int] = []

    for images, labels in datasets["test"]:
        probs = model.predict(images, verbose=0)
        preds = np.argmax(probs, axis=1)
        y_true_list.extend(labels.numpy().tolist())
        y_pred_list.extend(preds.tolist())

    report = compute_classification_metrics(
        y_true=np.array(y_true_list),
        y_pred=np.array(y_pred_list),
        class_names=saved_classes,
    )

    config.evaluation_report_path.parent.mkdir(parents=True, exist_ok=True)
    with config.evaluation_report_path.open("w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)

    print(f"[EVAL] Overall Test Accuracy: {report['overall_accuracy']:.4f}")
    print(f"[EVAL] Saved report to: {config.evaluation_report_path}")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate TensorFlow crop disease model.")
    parser.add_argument("--dataset-dir", type=Path, default=TensorFlowConfig().dataset_dir)
    args = parser.parse_args()
    evaluate_model(TensorFlowConfig(dataset_dir=args.dataset_dir))


if __name__ == "__main__":
    main()
