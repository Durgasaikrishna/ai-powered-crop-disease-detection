"""Dataset loading and preprocessing utilities for TensorFlow."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

import tensorflow as tf


def normalize_image(image: tf.Tensor, label: tf.Tensor) -> Tuple[tf.Tensor, tf.Tensor]:
    """Normalize uint8 [0, 255] image values to float32 [0.0, 1.0]."""
    image = tf.cast(image, tf.float32) / 255.0
    return image, label


def build_augmentation_layer() -> tf.keras.Sequential:
    """Create lightweight data augmentation for training leaf images."""
    return tf.keras.Sequential(
        [
            tf.keras.layers.RandomFlip("horizontal_and_vertical"),
            tf.keras.layers.RandomRotation(0.15),
            tf.keras.layers.RandomZoom(0.10),
            tf.keras.layers.RandomContrast(0.10),
        ],
        name="leaf_augmentation",
    )


def load_split_datasets(
    dataset_dir: Path,
    image_size: int = 224,
    batch_size: int = 32,
    seed: int = 42,
) -> Tuple[Dict[str, tf.data.Dataset], List[str]]:
    """Load pre-split ``train``, ``val``, and ``test`` image datasets.

    Expected layout::

        datasets/processed/
          train/<class_name>/*.jpg
          val/<class_name>/*.jpg
          test/<class_name>/*.jpg
    """
    train_dir = dataset_dir / "train"
    val_dir = dataset_dir / "val"
    test_dir = dataset_dir / "test"

    for required_dir in (train_dir, val_dir, test_dir):
        if not required_dir.exists():
            raise FileNotFoundError(
                f"Expected dataset split folder at '{required_dir}'. "
                "Run `python datasets/prepare_dataset.py` first."
            )

    raw_train = tf.keras.utils.image_dataset_from_directory(
        train_dir,
        image_size=(image_size, image_size),
        batch_size=batch_size,
        label_mode="int",
        shuffle=True,
        seed=seed,
    )
    class_names = list(raw_train.class_names)

    raw_val = tf.keras.utils.image_dataset_from_directory(
        val_dir,
        class_names=class_names,
        image_size=(image_size, image_size),
        batch_size=batch_size,
        label_mode="int",
        shuffle=False,
    )
    raw_test = tf.keras.utils.image_dataset_from_directory(
        test_dir,
        class_names=class_names,
        image_size=(image_size, image_size),
        batch_size=batch_size,
        label_mode="int",
        shuffle=False,
    )

    autotune = tf.data.AUTOTUNE
    augmentation = build_augmentation_layer()

    train_ds = (
        raw_train.map(normalize_image, num_parallel_calls=autotune)
        .map(lambda x, y: (augmentation(x, training=True), y), num_parallel_calls=autotune)
        .prefetch(autotune)
    )
    val_ds = raw_val.map(normalize_image, num_parallel_calls=autotune).prefetch(autotune)
    test_ds = raw_test.map(normalize_image, num_parallel_calls=autotune).prefetch(autotune)

    return {"train": train_ds, "val": val_ds, "test": test_ds}, class_names
