"""Virtual drawing canvas used by the air-writing app.

The canvas stores strokes as lists of ``(x, y)`` points so that we can:

* render them on top of the webcam feed,
* apply optional one-euro smoothing to reduce jitter,
* segment them into individual characters for recognition.

It is intentionally kept free of OpenCV UI code so it can be reused from either
the OpenCV main loop or a Streamlit frontend.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Tuple

import cv2
import numpy as np

Point = Tuple[int, int]


@dataclass
class Stroke:
    """A single pen-down-to-pen-up stroke on the canvas."""

    points: List[Point] = field(default_factory=list)
    color: Tuple[int, int, int] = (255, 255, 255)
    thickness: int = 6

    def add(self, point: Point) -> None:
        self.points.append(point)

    @property
    def is_empty(self) -> bool:
        return len(self.points) < 2


class AirCanvas:
    """Accumulates strokes drawn in the air and renders them as an overlay."""

    def __init__(
        self,
        width: int,
        height: int,
        smoothing: float = 0.6,
        min_point_distance: int = 3,
        color: Tuple[int, int, int] = (255, 255, 255),
        thickness: int = 6,
    ) -> None:
        if not 0.0 <= smoothing < 1.0:
            raise ValueError("smoothing must be in [0, 1)")
        self.width = width
        self.height = height
        self.smoothing = smoothing
        self.min_point_distance = max(1, int(min_point_distance))
        self.color = color
        self.thickness = thickness

        self._strokes: List[Stroke] = []
        self._active: Optional[Stroke] = None
        self._smoothed: Optional[np.ndarray] = None  # EMA of last point

    # ------------------------------------------------------------ drawing
    def start_stroke(self) -> None:
        """Begin a new stroke. Idempotent if one is already active."""
        if self._active is None:
            self._active = Stroke(color=self.color, thickness=self.thickness)
            self._strokes.append(self._active)
            self._smoothed = None

    def end_stroke(self) -> None:
        """Finalize the current stroke (pen up)."""
        if self._active is not None and self._active.is_empty:
            # Drop zero/one-point strokes so they don't pollute recognition.
            self._strokes.pop()
        self._active = None
        self._smoothed = None

    def add_point(self, point: Point) -> None:
        """Append a point to the active stroke, applying EMA smoothing."""
        if self._active is None:
            self.start_stroke()
        assert self._active is not None

        pt = np.asarray(point, dtype=np.float32)
        if self._smoothed is None:
            self._smoothed = pt
        else:
            a = self.smoothing
            self._smoothed = a * self._smoothed + (1.0 - a) * pt

        smoothed_pt = (int(self._smoothed[0]), int(self._smoothed[1]))
        if self._active.points:
            last = self._active.points[-1]
            if abs(smoothed_pt[0] - last[0]) + abs(smoothed_pt[1] - last[1]) < self.min_point_distance:
                return
        self._active.add(smoothed_pt)

    # ------------------------------------------------------------ state
    def clear(self) -> None:
        self._strokes.clear()
        self._active = None
        self._smoothed = None

    @property
    def strokes(self) -> List[Stroke]:
        return list(self._strokes)

    @property
    def is_empty(self) -> bool:
        return not any(not s.is_empty for s in self._strokes)

    # ------------------------------------------------------------ render
    def render(self, background: Optional[np.ndarray] = None) -> np.ndarray:
        """Return an image with all strokes drawn on it."""
        if background is None:
            canvas = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        else:
            canvas = background.copy()
            if canvas.shape[:2] != (self.height, self.width):
                canvas = cv2.resize(canvas, (self.width, self.height))
        for stroke in self._strokes:
            if stroke.is_empty:
                continue
            pts = np.asarray(stroke.points, dtype=np.int32)
            cv2.polylines(
                canvas,
                [pts],
                isClosed=False,
                color=stroke.color,
                thickness=stroke.thickness,
                lineType=cv2.LINE_AA,
            )
        return canvas

    def render_mask(self) -> np.ndarray:
        """Binary mask (255 where strokes exist) used by the recognizer."""
        mask = np.zeros((self.height, self.width), dtype=np.uint8)
        for stroke in self._strokes:
            if stroke.is_empty:
                continue
            pts = np.asarray(stroke.points, dtype=np.int32)
            cv2.polylines(
                mask,
                [pts],
                isClosed=False,
                color=255,
                thickness=max(stroke.thickness, 4),
                lineType=cv2.LINE_AA,
            )
        return mask

    def overlay_on(self, frame: np.ndarray, alpha: float = 1.0) -> np.ndarray:
        """Blend the canvas strokes on top of a BGR frame."""
        mask = self.render_mask()
        strokes_img = self.render()
        if frame.shape[:2] != (self.height, self.width):
            frame = cv2.resize(frame, (self.width, self.height))
        out = frame.copy()
        mask_bool = mask > 0
        if alpha >= 1.0:
            out[mask_bool] = strokes_img[mask_bool]
        else:
            out[mask_bool] = (
                alpha * strokes_img[mask_bool] + (1 - alpha) * frame[mask_bool]
            ).astype(np.uint8)
        return out
