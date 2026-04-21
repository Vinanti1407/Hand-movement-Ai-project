"""Hand tracking powered by MediaPipe Hands.

The :class:`HandTracker` wraps ``mediapipe.solutions.hands`` and exposes a tiny
state machine that classifies the user's hand pose into the gestures that the
air-writing application needs:

* ``DRAW``  – only the index finger is extended → the fingertip leaves a mark.
* ``HOVER`` – index and middle fingers extended → move the cursor without
  drawing (used as a "pen up" signal between characters).
* ``CLEAR`` – an open palm (four fingers extended) → wipe the canvas.
* ``IDLE``  – hand closed / not enough fingers up → do nothing.
* ``NONE``  – no hand detected in the frame.

The finger-state heuristic is intentionally simple (comparing fingertip vs.
lower-joint y-coordinates) because MediaPipe landmarks are already normalized
and this keeps the module dependency-free beyond MediaPipe + NumPy.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import List, Optional, Tuple

import mediapipe as mp
import numpy as np

# MediaPipe landmark indices (see
# https://developers.google.com/mediapipe/solutions/vision/hand_landmarker)
_FINGER_TIPS = [4, 8, 12, 16, 20]
_FINGER_PIPS = [3, 6, 10, 14, 18]


class HandState(str, Enum):
    """High-level gesture the tracker reports for each frame."""

    NONE = "none"
    IDLE = "idle"
    DRAW = "draw"
    HOVER = "hover"
    CLEAR = "clear"


@dataclass
class TrackingResult:
    """Per-frame output of :meth:`HandTracker.process`."""

    state: HandState
    index_tip: Optional[Tuple[int, int]]
    landmarks: Optional[np.ndarray]  # shape (21, 3) in pixel coords (x, y, z)


class HandTracker:
    """Thin wrapper around MediaPipe Hands with a finger-state classifier."""

    def __init__(
        self,
        max_num_hands: int = 1,
        min_detection_confidence: float = 0.6,
        min_tracking_confidence: float = 0.5,
    ) -> None:
        self._hands = mp.solutions.hands.Hands(
            static_image_mode=False,
            max_num_hands=max_num_hands,
            model_complexity=1,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )
        self._drawing = mp.solutions.drawing_utils
        self._styles = mp.solutions.drawing_styles

    # ------------------------------------------------------------------ API
    def process(self, frame_bgr: np.ndarray) -> TrackingResult:
        """Run hand detection on a BGR frame and return gesture + fingertip."""
        frame_rgb = frame_bgr[:, :, ::-1]
        frame_rgb.flags.writeable = False
        result = self._hands.process(frame_rgb)
        frame_rgb.flags.writeable = True

        if not result.multi_hand_landmarks:
            return TrackingResult(HandState.NONE, None, None)

        h, w = frame_bgr.shape[:2]
        landmarks_norm = result.multi_hand_landmarks[0]
        landmarks_px = np.array(
            [(lm.x * w, lm.y * h, lm.z) for lm in landmarks_norm.landmark],
            dtype=np.float32,
        )
        handedness = (
            result.multi_handedness[0].classification[0].label
            if result.multi_handedness
            else "Right"
        )

        fingers_up = self._fingers_up(landmarks_px, handedness)
        state = self._classify(fingers_up)
        index_tip = (int(landmarks_px[8, 0]), int(landmarks_px[8, 1]))
        return TrackingResult(state, index_tip, landmarks_px)

    def draw_landmarks(self, frame_bgr: np.ndarray, landmarks_px: np.ndarray) -> None:
        """Render MediaPipe skeleton on the frame for visual feedback."""
        if landmarks_px is None:
            return
        proto = mp.solutions.hands.HandLandmark  # noqa: F841 (imported for clarity)
        mp_landmarks = mp.solutions.hands.HandLandmark
        # Build a NormalizedLandmarkList expected by drawing_utils.
        from mediapipe.framework.formats import landmark_pb2

        h, w = frame_bgr.shape[:2]
        msg = landmark_pb2.NormalizedLandmarkList()
        for x, y, z in landmarks_px:
            lm = msg.landmark.add()
            lm.x, lm.y, lm.z = float(x / w), float(y / h), float(z)
        self._drawing.draw_landmarks(
            frame_bgr,
            msg,
            mp.solutions.hands.HAND_CONNECTIONS,
            self._styles.get_default_hand_landmarks_style(),
            self._styles.get_default_hand_connections_style(),
        )

    def close(self) -> None:
        self._hands.close()

    def __enter__(self) -> "HandTracker":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    # ------------------------------------------------------------- internals
    @staticmethod
    def _fingers_up(landmarks_px: np.ndarray, handedness: str) -> List[bool]:
        """Return a 5-element list: thumb, index, middle, ring, pinky extended."""
        fingers: List[bool] = []

        # Thumb uses x-axis comparison because it bends sideways.
        if handedness == "Right":
            fingers.append(landmarks_px[_FINGER_TIPS[0], 0] < landmarks_px[_FINGER_PIPS[0], 0])
        else:
            fingers.append(landmarks_px[_FINGER_TIPS[0], 0] > landmarks_px[_FINGER_PIPS[0], 0])

        # Other fingers: tip is above (smaller y) than the PIP joint when extended.
        for tip, pip in zip(_FINGER_TIPS[1:], _FINGER_PIPS[1:]):
            fingers.append(landmarks_px[tip, 1] < landmarks_px[pip, 1])

        return fingers

    @staticmethod
    def _classify(fingers_up: List[bool]) -> HandState:
        _, index, middle, ring, pinky = fingers_up
        if index and not middle and not ring and not pinky:
            return HandState.DRAW
        if index and middle and not ring and not pinky:
            return HandState.HOVER
        if index and middle and ring and pinky:
            return HandState.CLEAR
        return HandState.IDLE
