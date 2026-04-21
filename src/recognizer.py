"""Character recognizer for air-writing strokes.

The canvas mask is segmented into per-character crops (see :mod:`src.utils`) and
each crop is classified with a CNN trained on the EMNIST ByClass / Letters
split. The module is designed so that the rest of the app still works when no
trained model is available – predictions simply return ``"?"`` placeholders and
a warning so the user can exercise the drawing workflow end-to-end without
first running the training script.

Train a model with::

    python scripts/train_emnist.py --split letters --epochs 8

That saves ``models/emnist_letters.keras`` which is what
``CharacterRecognizer`` loads by default.
"""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from typing import List, Optional, Sequence

import numpy as np

from .utils import (
    crop_and_pad_to_square,
    normalize_for_model,
    segment_characters,
)

log = logging.getLogger(__name__)

# EMNIST "Letters" labels are 1..26 → map to uppercase A..Z.
_LETTERS_CLASSES = [chr(ord("A") + i) for i in range(26)]

# EMNIST "ByClass" combines digits + upper + lower case (62 classes).
_BYCLASS_CLASSES = (
    [str(d) for d in range(10)]
    + [chr(ord("A") + i) for i in range(26)]
    + [chr(ord("a") + i) for i in range(26)]
)


@dataclass
class Prediction:
    character: str
    confidence: float


class CharacterRecognizer:
    """Lazy-loading TensorFlow character classifier."""

    def __init__(
        self,
        model_path: Optional[str] = None,
        classes: Optional[Sequence[str]] = None,
        min_confidence: float = 0.25,
    ) -> None:
        self.model_path = model_path or os.path.join("models", "emnist_letters.keras")
        self.classes = list(classes) if classes is not None else _LETTERS_CLASSES
        self.min_confidence = min_confidence
        self._model = None  # lazy

    # ------------------------------------------------------------ loading
    @property
    def is_ready(self) -> bool:
        return self._model is not None or os.path.exists(self.model_path)

    def _ensure_model(self) -> bool:
        if self._model is not None:
            return True
        if not os.path.exists(self.model_path):
            log.warning(
                "Recognizer model not found at %s – predictions will be '?'. "
                "Train one with `python scripts/train_emnist.py`.",
                self.model_path,
            )
            return False
        # Import TensorFlow lazily so the app starts even when TF is slow to load.
        import tensorflow as tf  # noqa: WPS433 (local import is intentional)

        log.info("Loading recognizer model from %s", self.model_path)
        self._model = tf.keras.models.load_model(self.model_path)
        # Infer class count from the final dense layer if possible.
        try:
            out_units = int(self._model.output_shape[-1])
            if out_units == 26 and len(self.classes) != 26:
                self.classes = list(_LETTERS_CLASSES)
            elif out_units == 62 and len(self.classes) != 62:
                self.classes = list(_BYCLASS_CLASSES)
        except Exception:  # noqa: BLE001 – shape introspection is best-effort
            pass
        return True

    # ------------------------------------------------------------ predict
    def predict_character(self, char_img: np.ndarray) -> Prediction:
        """Predict a single 28×28 grayscale character image."""
        if not self._ensure_model():
            return Prediction("?", 0.0)
        x = normalize_for_model(char_img)[None, ...]
        probs = self._model.predict(x, verbose=0)[0]  # type: ignore[union-attr]
        idx = int(np.argmax(probs))
        confidence = float(probs[idx])
        if confidence < self.min_confidence:
            return Prediction("?", confidence)
        return Prediction(self.classes[idx], confidence)

    def predict_from_mask(self, mask: np.ndarray) -> List[Prediction]:
        """Segment a canvas mask into characters and classify each."""
        boxes = segment_characters(mask)
        return [
            self.predict_character(crop_and_pad_to_square(mask, box)) for box in boxes
        ]

    @staticmethod
    def join(predictions: Sequence[Prediction]) -> str:
        return "".join(p.character for p in predictions)
