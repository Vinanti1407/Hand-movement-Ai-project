"""Image / stroke utilities shared by multiple modules."""

from __future__ import annotations

from typing import List, Tuple

import cv2
import numpy as np


def segment_characters(
    mask: np.ndarray,
    min_area: int = 120,
    horizontal_merge_gap: int = 12,
) -> List[Tuple[int, int, int, int]]:
    """Return bounding boxes ``(x, y, w, h)`` for each character in *mask*.

    The canvas mask is a single-channel image where strokes are 255 and the
    background is 0. We dilate the mask slightly so that disconnected pen
    strokes from the same character (e.g. the dot of an "i") merge into one
    connected component, run connected-components, then sort left-to-right.
    Nearby boxes (small horizontal gap) can optionally be merged, which helps
    when a character is drawn with multiple disjoint strokes.
    """
    if mask.ndim != 2:
        raise ValueError("mask must be a 2D image")

    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (7, 7))
    dilated = cv2.dilate(mask, kernel, iterations=2)
    num_labels, _, stats, _ = cv2.connectedComponentsWithStats(dilated, connectivity=8)

    boxes: List[Tuple[int, int, int, int]] = []
    for i in range(1, num_labels):  # label 0 is background
        x, y, w, h, area = stats[i]
        if area < min_area:
            continue
        boxes.append((int(x), int(y), int(w), int(h)))
    boxes.sort(key=lambda b: b[0])

    if horizontal_merge_gap > 0 and boxes:
        merged: List[Tuple[int, int, int, int]] = [boxes[0]]
        for x, y, w, h in boxes[1:]:
            px, py, pw, ph = merged[-1]
            if x - (px + pw) <= horizontal_merge_gap:
                nx = min(px, x)
                ny = min(py, y)
                nx2 = max(px + pw, x + w)
                ny2 = max(py + ph, y + h)
                merged[-1] = (nx, ny, nx2 - nx, ny2 - ny)
            else:
                merged.append((x, y, w, h))
        boxes = merged
    return boxes


def crop_and_pad_to_square(
    mask: np.ndarray,
    box: Tuple[int, int, int, int],
    out_size: int = 28,
    pad_ratio: float = 0.2,
) -> np.ndarray:
    """Crop *box* from *mask*, center it on a square canvas, and resize to
    ``out_size × out_size``.

    The output matches the EMNIST preprocessing expected by the CNN: a 28×28
    grayscale image with the character roughly centered, white (255) strokes on
    a black (0) background.
    """
    x, y, w, h = box
    crop = mask[y : y + h, x : x + w]
    side = int(max(w, h) * (1.0 + pad_ratio))
    square = np.zeros((side, side), dtype=np.uint8)
    off_x = (side - w) // 2
    off_y = (side - h) // 2
    square[off_y : off_y + h, off_x : off_x + w] = crop
    resized = cv2.resize(square, (out_size, out_size), interpolation=cv2.INTER_AREA)
    return resized


def normalize_for_model(char_img: np.ndarray) -> np.ndarray:
    """Scale a uint8 28×28 image to ``float32`` in [0, 1] with shape (28, 28, 1)."""
    if char_img.dtype != np.float32:
        char_img = char_img.astype(np.float32) / 255.0
    if char_img.ndim == 2:
        char_img = char_img[..., None]
    return char_img


def hstack_preview(boxes_crops: List[np.ndarray], cell: int = 48) -> np.ndarray:
    """Horizontally stack 28×28 crops for a quick visual preview."""
    if not boxes_crops:
        return np.zeros((cell, cell, 3), dtype=np.uint8)
    tiles = []
    for crop in boxes_crops:
        tile = cv2.resize(crop, (cell, cell), interpolation=cv2.INTER_NEAREST)
        if tile.ndim == 2:
            tile = cv2.cvtColor(tile, cv2.COLOR_GRAY2BGR)
        tiles.append(tile)
    return np.hstack(tiles)
