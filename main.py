"""Standalone OpenCV entrypoint for the air-writing system.

This is the simplest way to try the app – no Streamlit, just a webcam window::

    python main.py

Gestures (single hand):

* Index finger only         → draw
* Index + middle fingers    → hover (move without drawing)
* All four fingers up       → clear the canvas
* Press ``p``               → predict text from the current canvas
* Press ``c``               → clear the canvas
* Press ``s``               → save the canvas to ``air_writing_output.png``
* Press ``q`` / ``ESC``     → quit
"""

from __future__ import annotations

import argparse
import logging
import sys
import time

import cv2
import numpy as np

from src import AirCanvas, CharacterRecognizer, HandState, HandTracker

log = logging.getLogger("air_writing")


def _draw_hud(frame: np.ndarray, state: HandState, text: str, fps: float) -> None:
    h, w = frame.shape[:2]
    cv2.rectangle(frame, (0, 0), (w, 40), (0, 0, 0), -1)
    cv2.putText(
        frame,
        f"state:{state.value}  fps:{fps:4.1f}  keys: [p]redict [c]lear [s]ave [q]uit",
        (10, 27),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (255, 255, 255),
        1,
        cv2.LINE_AA,
    )
    if text:
        cv2.rectangle(frame, (0, h - 50), (w, h), (0, 0, 0), -1)
        cv2.putText(
            frame,
            f"Recognized: {text}",
            (10, h - 18),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2,
            cv2.LINE_AA,
        )


def run(camera_index: int, width: int, height: int, model_path: str | None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

    cap = cv2.VideoCapture(camera_index)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
    if not cap.isOpened():
        log.error("Could not open webcam at index %d", camera_index)
        return 1

    tracker = HandTracker()
    canvas: AirCanvas | None = None
    recognizer = CharacterRecognizer(model_path=model_path) if model_path else CharacterRecognizer()
    recognized_text = ""

    last_t = time.time()
    fps = 0.0
    clear_hold_start: float | None = None

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                log.warning("Failed to read frame from webcam")
                break
            frame = cv2.flip(frame, 1)  # mirror so motion feels natural
            h, w = frame.shape[:2]
            if canvas is None:
                canvas = AirCanvas(width=w, height=h)

            result = tracker.process(frame)

            if result.state == HandState.DRAW and result.index_tip is not None:
                canvas.add_point(result.index_tip)
                clear_hold_start = None
            else:
                canvas.end_stroke()
                if result.state == HandState.CLEAR:
                    # Require holding the open-palm gesture briefly to avoid accidents.
                    if clear_hold_start is None:
                        clear_hold_start = time.time()
                    elif time.time() - clear_hold_start > 0.8:
                        canvas.clear()
                        recognized_text = ""
                        clear_hold_start = None
                else:
                    clear_hold_start = None

            # Visual feedback
            display = canvas.overlay_on(frame)
            if result.landmarks is not None:
                tracker.draw_landmarks(display, result.landmarks)
            if result.index_tip is not None:
                cv2.circle(display, result.index_tip, 8, (0, 255, 255), 2)

            now = time.time()
            dt = now - last_t
            if dt > 0:
                fps = 0.9 * fps + 0.1 * (1.0 / dt)
            last_t = now
            _draw_hud(display, result.state, recognized_text, fps)

            cv2.imshow("Air Writing", display)
            key = cv2.waitKey(1) & 0xFF
            if key in (ord("q"), 27):
                break
            if key == ord("c"):
                canvas.clear()
                recognized_text = ""
            if key == ord("s"):
                cv2.imwrite("air_writing_output.png", canvas.render())
                log.info("Saved canvas to air_writing_output.png")
            if key == ord("p"):
                mask = canvas.render_mask()
                preds = recognizer.predict_from_mask(mask)
                recognized_text = recognizer.join(preds)
                log.info("Predictions: %s", recognized_text)
    finally:
        cap.release()
        cv2.destroyAllWindows()
        tracker.close()
    return 0


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--camera", type=int, default=0, help="Webcam index (default 0)")
    p.add_argument("--width", type=int, default=960)
    p.add_argument("--height", type=int, default=720)
    p.add_argument(
        "--model",
        default=None,
        help="Path to a trained Keras model (default: models/emnist_letters.keras)",
    )
    return p.parse_args()


if __name__ == "__main__":
    args = parse_args()
    sys.exit(run(args.camera, args.width, args.height, args.model))
