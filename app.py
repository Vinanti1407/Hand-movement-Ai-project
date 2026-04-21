"""Streamlit frontend for the air-writing system.

Run with::

    streamlit run app.py

The UI shows the live webcam feed with a drawing overlay, a sidebar with
recognition controls, and the recognized text. It uses
``streamlit-webrtc`` to stream frames from the user's webcam to a per-frame
callback that forwards them to the :class:`HandTracker` / :class:`AirCanvas`
pair from :mod:`src`.
"""

from __future__ import annotations

import logging
import threading
from dataclasses import dataclass, field
from typing import List, Optional

import av
import cv2
import numpy as np
import streamlit as st
from streamlit_webrtc import VideoProcessorBase, WebRtcMode, webrtc_streamer

from src import AirCanvas, CharacterRecognizer, HandState, HandTracker
from src.recognizer import Prediction

log = logging.getLogger(__name__)


@dataclass
class _SharedState:
    """State shared between Streamlit's main thread and the WebRTC worker."""

    lock: threading.Lock = field(default_factory=threading.Lock)
    canvas: Optional[AirCanvas] = None
    last_state: HandState = HandState.NONE
    last_predictions: List[Prediction] = field(default_factory=list)
    clear_requested: bool = False
    predict_requested: bool = False


class AirWritingProcessor(VideoProcessorBase):
    def __init__(self) -> None:
        self.tracker = HandTracker()
        self.recognizer = CharacterRecognizer()
        self.state = _SharedState()
        self._last_clear_hold: Optional[float] = None

    # -------------------------------------------- main per-frame callback
    def recv(self, frame: av.VideoFrame) -> av.VideoFrame:
        img = frame.to_ndarray(format="bgr24")
        img = cv2.flip(img, 1)
        h, w = img.shape[:2]

        with self.state.lock:
            if self.state.canvas is None:
                self.state.canvas = AirCanvas(width=w, height=h)
            canvas = self.state.canvas
            if self.state.clear_requested:
                canvas.clear()
                self.state.last_predictions = []
                self.state.clear_requested = False
            predict_now = self.state.predict_requested
            self.state.predict_requested = False

        result = self.tracker.process(img)

        if result.state == HandState.DRAW and result.index_tip is not None:
            canvas.add_point(result.index_tip)
        else:
            canvas.end_stroke()
            if result.state == HandState.CLEAR:
                canvas.clear()
                with self.state.lock:
                    self.state.last_predictions = []

        display = canvas.overlay_on(img)
        if result.landmarks is not None:
            self.tracker.draw_landmarks(display, result.landmarks)
        if result.index_tip is not None:
            cv2.circle(display, result.index_tip, 8, (0, 255, 255), 2)
        cv2.putText(
            display,
            f"gesture: {result.state.value}",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2,
            cv2.LINE_AA,
        )

        with self.state.lock:
            self.state.last_state = result.state

        if predict_now:
            mask = canvas.render_mask()
            preds = self.recognizer.predict_from_mask(mask)
            with self.state.lock:
                self.state.last_predictions = preds

        return av.VideoFrame.from_ndarray(display, format="bgr24")


# ---------------------------------------------------------------- UI code
def main() -> None:
    st.set_page_config(page_title="Air Writing", layout="wide")
    st.title("Air Writing System")
    st.caption(
        "Draw letters in the air with your index finger. "
        "Index only → draw · Index+middle → hover · Open palm → clear."
    )

    ctx = webrtc_streamer(
        key="air-writing",
        mode=WebRtcMode.SENDRECV,
        video_processor_factory=AirWritingProcessor,
        media_stream_constraints={"video": True, "audio": False},
        async_processing=True,
    )

    with st.sidebar:
        st.header("Controls")
        if st.button("Predict text", type="primary", use_container_width=True):
            if ctx.video_processor:
                with ctx.video_processor.state.lock:
                    ctx.video_processor.state.predict_requested = True
        if st.button("Clear canvas", use_container_width=True):
            if ctx.video_processor:
                with ctx.video_processor.state.lock:
                    ctx.video_processor.state.clear_requested = True

        st.divider()
        st.subheader("Recognized text")
        if ctx.video_processor:
            with ctx.video_processor.state.lock:
                preds = list(ctx.video_processor.state.last_predictions)
                gesture = ctx.video_processor.state.last_state.value
            if preds:
                text = "".join(p.character for p in preds)
                avg_conf = float(np.mean([p.confidence for p in preds]))
                st.markdown(f"### `{text}`")
                st.caption(f"avg confidence: {avg_conf:.2f}")
            else:
                st.markdown("_(no predictions yet – draw something and press **Predict text**)_")
            st.caption(f"gesture: `{gesture}`")

        st.divider()
        st.markdown(
            "**Tips**\n\n"
            "- Train the recognizer first: `python scripts/train_emnist.py`.\n"
            "- Write each character roughly in the center of the view with clear gaps.\n"
            "- Use the *hover* gesture (index+middle) to move between letters.\n"
        )


if __name__ == "__main__":
    main()
