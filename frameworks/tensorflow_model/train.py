"""Training entrypoint for the TensorFlow crop disease detection model."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import tensorflow as tf

from frameworks.tensorflow_model.config import TensorFlowConfig
from frameworks.tensorflow_model.dataset import load_split_datasets
from frameworks.tensorflow_model.model import (
    build_custom_cnn_model,
    build_transfer_learning_model,
)


def train_model(
    config: TensorFlowConfig,
    architecture: str = "mobilenetv2",
    epochs: int | None = None,
    fine_tune_epochs: int | None = None,
    batch_size: int | None = None,
) -> dict:
    """Train and save the TensorFlow crop disease model and class label map."""
    tf.keras.utils.set_random_seed(config.seed)

    effective_batch = batch_size or config.batch_size
    effective_epochs = epochs if epochs is not None else config.epochs
    effective_ft_epochs = (
        fine_tune_epochs if fine_tune_epochs is not None else config.fine_tune_epochs
    )

    datasets, class_names = load_split_datasets(
        dataset_dir=config.dataset_dir,
        image_size=config.image_size,
        batch_size=effective_batch,
        seed=config.seed,
    )

    config.model_path.parent.mkdir(parents=True, exist_ok=True)
    config.class_names_path.parent.mkdir(parents=True, exist_ok=True)

    with config.class_names_path.open("w", encoding="utf-8") as fh:
        json.dump(class_names, fh, indent=2)

    callbacks = [
        tf.keras.callbacks.ModelCheckpoint(
            filepath=str(config.model_path),
            monitor="val_accuracy",
            save_best_only=True,
            verbose=1,
        ),
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss",
            patience=4,
            restore_best_weights=True,
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.5,
            patience=2,
            min_lr=1e-6,
        ),
    ]

    if architecture == "custom_cnn":
        model = build_custom_cnn_model(
            num_classes=len(class_names),
            image_size=config.image_size,
            learning_rate=config.learning_rate,
        )
        history = model.fit(
            datasets["train"],
            validation_data=datasets["val"],
            epochs=effective_epochs,
            callbacks=callbacks,
        )
        combined_history = dict(history.history)
    else:
        model, base_model = build_transfer_learning_model(
            num_classes=len(class_names),
            image_size=config.image_size,
            learning_rate=config.learning_rate,
        )
        history_stage1 = model.fit(
            datasets["train"],
            validation_data=datasets["val"],
            epochs=effective_epochs,
            callbacks=callbacks,
        )
        combined_history = {k: list(v) for k, v in history_stage1.history.items()}

        if effective_ft_epochs > 0:
            base_model.trainable = True
            # Keep early low-level edge detectors frozen; fine-tune top layers.
            fine_tune_at = int(len(base_model.layers) * 0.7)
            for layer in base_model.layers[:fine_tune_at]:
                layer.trainable = False

            model.compile(
                optimizer=tf.keras.optimizers.Adam(
                    learning_rate=config.fine_tune_learning_rate
                ),
                loss="sparse_categorical_crossentropy",
                metrics=["accuracy"],
            )
            history_stage2 = model.fit(
                datasets["train"],
                validation_data=datasets["val"],
                epochs=effective_epochs + effective_ft_epochs,
                initial_epoch=len(combined_history.get("loss", [])),
                callbacks=callbacks,
            )
            for key, values in history_stage2.history.items():
                combined_history.setdefault(key, []).extend(values)

    # Ensure best/final model is saved cleanly
    if not config.model_path.exists():
        model.save(config.model_path)

    test_loss, test_acc = model.evaluate(datasets["test"], verbose=0)
    summary = {
        "architecture": architecture,
        "num_classes": len(class_names),
        "class_names": class_names,
        "test_loss": float(test_loss),
        "test_accuracy": float(test_acc),
        "history": {
            key: [float(v) for v in vals] for key, vals in combined_history.items()
        },
    }
    with config.metrics_path.open("w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)

    print(f"[DONE] Saved TensorFlow model to: {config.model_path}")
    print(f"[DONE] Saved class names ({len(class_names)}) to: {config.class_names_path}")
    print(f"[DONE] Test Accuracy: {test_acc:.4f} | Test Loss: {test_loss:.4f}")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Train TensorFlow crop disease model.")
    parser.add_argument(
        "--dataset-dir",
        type=Path,
        default=TensorFlowConfig().dataset_dir,
        help="Path to processed dataset containing train/val/test folders.",
    )
    parser.add_argument(
        "--architecture",
        choices=["mobilenetv2", "custom_cnn"],
        default="mobilenetv2",
    )
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--fine-tune-epochs", type=int, default=5)
    parser.add_argument("--batch-size", type=int, default=32)
    args = parser.parse_args()

    cfg = TensorFlowConfig(dataset_dir=args.dataset_dir)
    train_model(
        config=cfg,
        architecture=args.architecture,
        epochs=args.epochs,
        fine_tune_epochs=args.fine_tune_epochs,
        batch_size=args.batch_size,
    )


if __name__ == "__main__":
    main()
