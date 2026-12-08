"""TensorFlow CNN and Transfer Learning model architectures."""

from __future__ import annotations

from typing import Tuple

import tensorflow as tf


def build_transfer_learning_model(
    num_classes: int,
    image_size: int = 224,
    learning_rate: float = 1e-3,
    weights: str | None = "imagenet",
) -> Tuple[tf.keras.Model, tf.keras.Model]:
    """Build a MobileNetV2 transfer learning classifier.

    Input tensors are normalized to ``[0.0, 1.0]`` externally; this model converts
    them to ``[-1.0, 1.0]`` internally to match MobileNetV2 ImageNet pretraining.
    """
    inputs = tf.keras.Input(shape=(image_size, image_size, 3), name="leaf_image")
    # Convert [0, 1] -> [-1, 1] expected by MobileNetV2
    x = tf.keras.layers.Rescaling(scale=2.0, offset=-1.0, name="mobilenet_rescale")(inputs)

    base_model = tf.keras.applications.MobileNetV2(
        input_shape=(image_size, image_size, 3),
        include_top=False,
        weights=weights,
    )
    base_model.trainable = False

    x = base_model(x, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D(name="global_avg_pool")(x)
    x = tf.keras.layers.Dropout(0.3, name="head_dropout")(x)
    x = tf.keras.layers.Dense(256, activation="relu", name="head_dense")(x)
    x = tf.keras.layers.Dropout(0.2, name="head_dropout_2")(x)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax", name="disease_probs")(x)

    model = tf.keras.Model(inputs=inputs, outputs=outputs, name="crop_disease_mobilenetv2")
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=learning_rate),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model, base_model


def build_custom_cnn_model(
    num_classes: int,
    image_size: int = 224,
    learning_rate: float = 1e-3,
) -> tf.keras.Model:
    """Build a lightweight custom CNN (useful for small experiments or offline runs)."""
    model = tf.keras.Sequential(
        [
            tf.keras.Input(shape=(image_size, image_size, 3)),
            tf.keras.layers.Conv2D(32, 3, padding="same", activation="relu"),
            tf.keras.layers.BatchNormalization(),
            tf.keras.layers.MaxPooling2D(),
            tf.keras.layers.Conv2D(64, 3, padding="same", activation="relu"),
            tf.keras.layers.BatchNormalization(),
            tf.keras.layers.MaxPooling2D(),
            tf.keras.layers.Conv2D(128, 3, padding="same", activation="relu"),
            tf.keras.layers.BatchNormalization(),
            tf.keras.layers.MaxPooling2D(),
            tf.keras.layers.GlobalAveragePooling2D(),
            tf.keras.layers.Dropout(0.3),
            tf.keras.layers.Dense(128, activation="relu"),
            tf.keras.layers.Dense(num_classes, activation="softmax"),
        ],
        name="crop_disease_custom_cnn",
    )
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=learning_rate),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model
