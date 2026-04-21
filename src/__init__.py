"""Air Writing System package.

Modules:
    hand_tracker: MediaPipe-based hand landmark detection and finger-state logic.
    canvas: Virtual canvas that records strokes and renders them as an overlay.
    recognizer: TensorFlow character classifier used to convert strokes to text.
    utils: Shared helpers (image preprocessing, stroke segmentation, drawing).

The top-level symbols are imported lazily via ``__getattr__`` so that importing
``src.canvas`` on its own does not pull in heavy optional dependencies such as
MediaPipe or TensorFlow.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

__all__ = ["HandTracker", "HandState", "AirCanvas", "CharacterRecognizer"]


if TYPE_CHECKING:  # pragma: no cover - only for type checkers
    from .canvas import AirCanvas
    from .hand_tracker import HandState, HandTracker
    from .recognizer import CharacterRecognizer


def __getattr__(name: str) -> Any:
    if name in {"HandTracker", "HandState"}:
        from .hand_tracker import HandState, HandTracker

        return {"HandTracker": HandTracker, "HandState": HandState}[name]
    if name == "AirCanvas":
        from .canvas import AirCanvas

        return AirCanvas
    if name == "CharacterRecognizer":
        from .recognizer import CharacterRecognizer

        return CharacterRecognizer
    raise AttributeError(f"module 'src' has no attribute {name!r}")
