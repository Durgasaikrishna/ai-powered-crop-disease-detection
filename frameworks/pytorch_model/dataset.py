"""PyTorch dataset loading, image resizing, normalization, and augmentation."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

from torch.utils.data import DataLoader
from torchvision import datasets, transforms

IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)


def build_transforms(image_size: int = 224) -> Dict[str, transforms.Compose]:
    """Create train and evaluation torchvision preprocessing pipelines."""
    train_transform = transforms.Compose(
        [
            transforms.Resize((image_size, image_size)),
            transforms.RandomHorizontalFlip(p=0.5),
            transforms.RandomVerticalFlip(p=0.2),
            transforms.RandomRotation(degrees=15),
            transforms.ColorJitter(brightness=0.15, contrast=0.15, saturation=0.15),
            transforms.ToTensor(),
            transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
        ]
    )
    eval_transform = transforms.Compose(
        [
            transforms.Resize((image_size, image_size)),
            transforms.ToTensor(),
            transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
        ]
    )
    return {"train": train_transform, "eval": eval_transform}


def create_dataloaders(
    dataset_dir: Path,
    image_size: int = 224,
    batch_size: int = 32,
    num_workers: int = 2,
) -> Tuple[Dict[str, DataLoader], List[str]]:
    """Load train, val, and test folders into PyTorch DataLoaders."""
    split_dirs = {
        "train": dataset_dir / "train",
        "val": dataset_dir / "val",
        "test": dataset_dir / "test",
    }
    for name, path in split_dirs.items():
        if not path.exists():
            raise FileNotFoundError(
                f"Missing PyTorch dataset split '{name}' at {path}. "
                "Run `python datasets/prepare_dataset.py` first."
            )

    tfms = build_transforms(image_size=image_size)
    train_ds = datasets.ImageFolder(split_dirs["train"], transform=tfms["train"])
    val_ds = datasets.ImageFolder(split_dirs["val"], transform=tfms["eval"])
    test_ds = datasets.ImageFolder(split_dirs["test"], transform=tfms["eval"])

    loaders = {
        "train": DataLoader(
            train_ds,
            batch_size=batch_size,
            shuffle=True,
            num_workers=num_workers,
            pin_memory=True,
        ),
        "val": DataLoader(
            val_ds,
            batch_size=batch_size,
            shuffle=False,
            num_workers=num_workers,
            pin_memory=True,
        ),
        "test": DataLoader(
            test_ds,
            batch_size=batch_size,
            shuffle=False,
            num_workers=num_workers,
            pin_memory=True,
        ),
    }
    return loaders, list(train_ds.classes)
