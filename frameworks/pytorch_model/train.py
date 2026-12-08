"""Experimental PyTorch training script for crop disease classification."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import torch
import torch.nn as nn

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from frameworks.pytorch_model.config import PyTorchConfig
from frameworks.pytorch_model.dataset import create_dataloaders
from frameworks.pytorch_model.model import CropDiseaseResNet18


def train_pytorch_model(
    config: PyTorchConfig,
    epochs: int | None = None,
    batch_size: int | None = None,
    pretrained: bool = True,
) -> dict:
    """Train the experimental PyTorch ResNet18 model and save best checkpoint."""
    torch.manual_seed(config.seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    effective_epochs = epochs if epochs is not None else config.epochs
    effective_batch = batch_size if batch_size is not None else config.batch_size

    loaders, class_names = create_dataloaders(
        dataset_dir=config.dataset_dir,
        image_size=config.image_size,
        batch_size=effective_batch,
        num_workers=config.num_workers,
    )

    config.model_path.parent.mkdir(parents=True, exist_ok=True)
    with config.class_names_path.open("w", encoding="utf-8") as fh:
        json.dump(class_names, fh, indent=2)

    model = CropDiseaseResNet18(num_classes=len(class_names), pretrained=pretrained).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=config.learning_rate, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode="min", factor=0.5, patience=2
    )

    best_val_acc = 0.0
    history = {"train_loss": [], "train_acc": [], "val_loss": [], "val_acc": []}

    for epoch in range(1, effective_epochs + 1):
        model.train()
        running_loss = 0.0
        correct = 0
        total = 0

        for images, labels in loaders["train"]:
            images, labels = images.to(device), labels.to(device)
            optimizer.zero_grad()
            logits = model(images)
            loss = criterion(logits, labels)
            loss.backward()
            optimizer.step()

            running_loss += loss.item() * images.size(0)
            preds = logits.argmax(dim=1)
            correct += int((preds == labels).sum().item())
            total += int(labels.size(0))

        train_loss = running_loss / max(1, total)
        train_acc = correct / max(1, total)

        model.eval()
        val_loss_sum = 0.0
        val_correct = 0
        val_total = 0
        with torch.no_grad():
            for images, labels in loaders["val"]:
                images, labels = images.to(device), labels.to(device)
                logits = model(images)
                loss = criterion(logits, labels)
                val_loss_sum += loss.item() * images.size(0)
                preds = logits.argmax(dim=1)
                val_correct += int((preds == labels).sum().item())
                val_total += int(labels.size(0))

        val_loss = val_loss_sum / max(1, val_total)
        val_acc = val_correct / max(1, val_total)
        scheduler.step(val_loss)

        history["train_loss"].append(round(train_loss, 4))
        history["train_acc"].append(round(train_acc, 4))
        history["val_loss"].append(round(val_loss, 4))
        history["val_acc"].append(round(val_acc, 4))

        print(
            f"[PyTorch Epoch {epoch}/{effective_epochs}] "
            f"train_loss={train_loss:.4f} train_acc={train_acc:.4f} "
            f"val_loss={val_loss:.4f} val_acc={val_acc:.4f}"
        )

        if val_acc >= best_val_acc:
            best_val_acc = val_acc
            torch.save(
                {
                    "model_state_dict": model.state_dict(),
                    "class_names": class_names,
                    "image_size": config.image_size,
                    "val_accuracy": val_acc,
                },
                config.model_path,
            )

    print(f"[DONE] Saved PyTorch checkpoint to: {config.model_path}")
    return {"best_val_accuracy": best_val_acc, "history": history, "class_names": class_names}


def main() -> None:
    parser = argparse.ArgumentParser(description="Train experimental PyTorch model.")
    parser.add_argument("--dataset-dir", type=Path, default=PyTorchConfig().dataset_dir)
    parser.add_argument("--epochs", type=int, default=12)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--no-pretrained", action="store_true")
    args = parser.parse_args()

    cfg = PyTorchConfig(dataset_dir=args.dataset_dir)
    train_pytorch_model(
        config=cfg,
        epochs=args.epochs,
        batch_size=args.batch_size,
        pretrained=not args.no_pretrained,
    )


if __name__ == "__main__":
    main()
