"""Tests for the drawing canvas and utility helpers.

These tests do not touch MediaPipe, TensorFlow, or the webcam so they can run
in any CI environment with only opencv-python + numpy installed.
"""

from __future__ import annotations

import numpy as np

from src.canvas import AirCanvas
from src.utils import crop_and_pad_to_square, segment_characters


def test_canvas_records_points_and_can_clear() -> None:
    canvas = AirCanvas(width=200, height=100, smoothing=0.0, min_point_distance=1)
    canvas.start_stroke()
    for x in range(10, 60):
        canvas.add_point((x, 50))
    canvas.end_stroke()

    assert not canvas.is_empty
    assert len(canvas.strokes) == 1
    assert len(canvas.strokes[0].points) > 10

    mask = canvas.render_mask()
    assert mask.shape == (100, 200)
    assert mask.max() == 255

    canvas.clear()
    assert canvas.is_empty
    assert canvas.render_mask().max() == 0


def test_canvas_smoothing_dampens_noise() -> None:
    canvas = AirCanvas(width=200, height=100, smoothing=0.8, min_point_distance=1)
    noisy = [(50, 50), (70, 50), (50, 50), (70, 50)]
    for pt in noisy:
        canvas.add_point(pt)
    canvas.end_stroke()

    xs = [p[0] for p in canvas.strokes[0].points]
    assert max(xs) - min(xs) < (70 - 50)


def test_segment_and_crop_gives_square_28x28() -> None:
    canvas = AirCanvas(width=200, height=100, smoothing=0.0, min_point_distance=1)
    # Two separated vertical strokes → two components.
    for y in range(20, 80):
        canvas.add_point((40, y))
    canvas.end_stroke()
    for y in range(20, 80):
        canvas.add_point((140, y))
    canvas.end_stroke()

    mask = canvas.render_mask()
    boxes = segment_characters(mask)
    assert len(boxes) == 2

    for box in boxes:
        crop = crop_and_pad_to_square(mask, box, out_size=28)
        assert crop.shape == (28, 28)
        assert crop.dtype == np.uint8
        assert crop.max() > 0
