"""Train a small CNN on EMNIST for the air-writing recognizer.

Usage::

    python scripts/train_emnist.py --split letters --epochs 8

The EMNIST dataset is downloaded automatically via ``tensorflow_datasets`` on
first run (~500 MB). After training, the model is saved to
``models/emnist_<split>.keras`` which the recognizer loads by default.
"""

from __future__ import annotations

import argparse
import os

import numpy as np


def _build_model(num_classes: int):
    import tensorflow as tf

    inputs = tf.keras.Input(shape=(28, 28, 1))
    x = tf.keras.layers.Conv2D(32, 3, activation="relu", padding="same")(inputs)
    x = tf.keras.layers.Conv2D(32, 3, activation="relu", padding="same")(x)
    x = tf.keras.layers.MaxPooling2D()(x)
    x = tf.keras.layers.Dropout(0.25)(x)
    x = tf.keras.layers.Conv2D(64, 3, activation="relu", padding="same")(x)
    x = tf.keras.layers.Conv2D(64, 3, activation="relu", padding="same")(x)
    x = tf.keras.layers.MaxPooling2D()(x)
    x = tf.keras.layers.Dropout(0.25)(x)
    x = tf.keras.layers.Flatten()(x)
    x = tf.keras.layers.Dense(256, activation="relu")(x)
    x = tf.keras.layers.Dropout(0.5)(x)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax")(x)
    model = tf.keras.Model(inputs, outputs, name="emnist_cnn")
    model.compile(
        optimizer=tf.keras.optimizers.Adam(1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


def _load_emnist(split: str):
    """Load EMNIST via tensorflow_datasets and return ``(x_train, y_train, x_test, y_test, num_classes)``.

    EMNIST images come transposed relative to MNIST – we rotate / flip so that
    orientation matches how users naturally write on the air-writing canvas.
    """
    import tensorflow_datasets as tfds

    name_map = {
        "letters": "emnist/letters",
        "byclass": "emnist/byclass",
        "digits": "emnist/digits",
        "balanced": "emnist/balanced",
    }
    if split not in name_map:
        raise ValueError(f"Unsupported EMNIST split: {split}")

    ds_train, ds_test = tfds.load(
        name_map[split],
        split=["train", "test"],
        as_supervised=True,
        batch_size=-1,
    )
    x_train, y_train = tfds.as_numpy(ds_train)
    x_test, y_test = tfds.as_numpy(ds_test)

    # EMNIST needs a transpose (flip across diagonal) to match "normal" orientation.
    x_train = np.transpose(x_train, (0, 2, 1, 3))
    x_test = np.transpose(x_test, (0, 2, 1, 3))

    # "Letters" labels are 1..26 → shift to 0..25.
    if split == "letters":
        y_train = y_train - 1
        y_test = y_test - 1

    x_train = x_train.astype("float32") / 255.0
    x_test = x_test.astype("float32") / 255.0

    num_classes = int(max(y_train.max(), y_test.max())) + 1
    return x_train, y_train, x_test, y_test, num_classes


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--split",
        default="letters",
        choices=["letters", "byclass", "digits", "balanced"],
        help="EMNIST split to train on (default: letters → A-Z).",
    )
    parser.add_argument("--epochs", type=int, default=8)
    parser.add_argument("--batch-size", type=int, default=256)
    parser.add_argument(
        "--output",
        default=None,
        help="Output model path. Defaults to models/emnist_<split>.keras.",
    )
    args = parser.parse_args()

    import tensorflow as tf  # noqa: F401 (import validates install)

    print(f"[train] loading EMNIST/{args.split} …")
    x_train, y_train, x_test, y_test, num_classes = _load_emnist(args.split)
    print(
        f"[train] train={x_train.shape} test={x_test.shape} classes={num_classes}"
    )

    model = _build_model(num_classes)
    model.summary()

    model.fit(
        x_train,
        y_train,
        validation_data=(x_test, y_test),
        epochs=args.epochs,
        batch_size=args.batch_size,
        verbose=2,
    )

    out_path = args.output or os.path.join("models", f"emnist_{args.split}.keras")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    model.save(out_path)
    print(f"[train] saved model to {out_path}")


if __name__ == "__main__":
    main()
