# Air Writing System

Write in the air with your finger — the system tracks your index finger via a
webcam, draws your strokes on a virtual canvas in real time, and converts the
result to text with a TensorFlow CNN.

![gesture cheatsheet](assets/gestures.svg)

## Features

- Real-time webcam capture (OpenCV)
- Hand landmark detection (MediaPipe Hands)
- Index-finger-tip tracking with **exponential moving-average smoothing** for
  jitter-free strokes
- Virtual canvas overlay on the live video
- Gesture-based controls:
  - **Index only** → draw
  - **Index + middle** → hover (pen up, move between characters)
  - **Open palm (four fingers up)** → clear the canvas
- Keyboard shortcuts in the OpenCV app (`p` predict, `c` clear, `s` save, `q` quit)
- Character recognition with a CNN trained on **EMNIST Letters** (A–Z)
- Two UIs:
  - `main.py` — minimal OpenCV window (fastest to try)
  - `app.py`  — Streamlit + WebRTC frontend

## Project layout

```
air-writing-system/
├── app.py                     # Streamlit UI entrypoint
├── main.py                    # OpenCV standalone entrypoint
├── requirements.txt           # Runtime dependencies
├── requirements-train.txt     # + tensorflow-datasets for training
├── scripts/
│   └── train_emnist.py        # Train the character recognizer
├── src/
│   ├── __init__.py
│   ├── hand_tracker.py        # MediaPipe wrapper + gesture classifier
│   ├── canvas.py              # Virtual drawing canvas (stroke storage + render)
│   ├── recognizer.py          # TensorFlow character classifier
│   └── utils.py               # Stroke segmentation + image preprocessing
└── models/                    # Trained .keras models land here (gitignored)
```

### Module responsibilities

| Module                  | Responsibility |
| ----------------------- | -------------- |
| `src/hand_tracker.py`   | Wraps `mediapipe.solutions.hands`. Converts landmarks to pixel coordinates and classifies the pose into `DRAW` / `HOVER` / `CLEAR` / `IDLE` / `NONE`. |
| `src/canvas.py`         | Stores strokes as `(x, y)` point lists, applies EMA smoothing, renders them on top of the video feed, and exposes a binary mask used for recognition. |
| `src/utils.py`          | Segments the canvas mask into per-character bounding boxes (connected components + dilation), crops & pads each character into a 28×28 image matching the EMNIST preprocessing. |
| `src/recognizer.py`     | Lazy-loads the trained Keras model and predicts a character per crop. Gracefully falls back to `"?"` when no model is available. |
| `scripts/train_emnist.py` | Trains a small CNN on EMNIST (letters/byclass/digits/balanced) and saves the model to `models/emnist_<split>.keras`. |
| `main.py`               | OpenCV main loop (webcam → tracker → canvas → display → keyboard shortcuts). |
| `app.py`                | Streamlit + WebRTC frontend exposing the same pipeline in the browser with "Predict" and "Clear" buttons. |

## Setup

### 1. Prerequisites

- Python **3.10** or **3.11** (MediaPipe wheels support these versions)
- A working webcam
- ~2 GB free disk space if you plan to train the recognizer

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. (Optional) Train the character recognizer

The repo ships without a pretrained model — training takes a few minutes on a
modern CPU and ~30 seconds on a GPU.

```bash
pip install -r requirements-train.txt
python scripts/train_emnist.py --split letters --epochs 8
```

This downloads EMNIST via `tensorflow_datasets` on first run and writes the
model to `models/emnist_letters.keras`, which the recognizer loads by default.

> **Note:** If you skip this step, the app still works for drawing — the
> recognizer will return `?` placeholders with a log warning.

## Running locally

### OpenCV app (recommended for a first try)

```bash
python main.py
```

Controls while the window is focused:

| Key     | Action                   |
| ------- | ------------------------ |
| `p`     | Predict text from canvas |
| `c`     | Clear the canvas         |
| `s`     | Save canvas to `.png`    |
| `q` / `ESC` | Quit                  |

### Streamlit app (in-browser)

```bash
streamlit run app.py
```

Then open the URL that Streamlit prints (usually http://localhost:8501), click
**Start** on the video widget to grant webcam access, and use the sidebar
buttons for *Predict text* and *Clear canvas*.

## How it works

1. **Capture** — `main.py` / `app.py` read BGR frames from the webcam and mirror them so motion feels natural.
2. **Track** — `HandTracker.process` runs MediaPipe Hands, returns 21 landmarks in pixel coordinates, and classifies the pose from the tips-vs-PIP joint positions.
3. **Draw** — When the gesture is `DRAW`, the index fingertip is appended to the current stroke on `AirCanvas` after EMA smoothing. Other gestures close the stroke or clear the canvas.
4. **Segment** — `utils.segment_characters` dilates the stroke mask and uses connected components to get one bounding box per character.
5. **Preprocess** — Each crop is centered on a square canvas and resized to 28×28 to match EMNIST.
6. **Classify** — `CharacterRecognizer` runs the CNN on each 28×28 image and joins the argmax characters into the final text.

## Tips for better recognition accuracy

- Train for more epochs or on the **`byclass`** split to support digits and lowercase letters: `python scripts/train_emnist.py --split byclass --epochs 12`.
- Write each character with clear horizontal spacing — overlapping characters merge into one bounding box.
- Keep your hand ~40–60 cm from the webcam; MediaPipe is most accurate in that range.
- Reduce `smoothing` in `AirCanvas` if strokes feel laggy, or raise `min_point_distance` if they feel noisy.

## Troubleshooting

| Symptom | Fix |
| ------- | --- |
| `Could not open webcam` | Try `python main.py --camera 1` (or 2). Make sure no other app is using the camera. |
| `ModuleNotFoundError: mediapipe` | Re-run `pip install -r requirements.txt` inside your venv. MediaPipe requires Python 3.10/3.11. |
| Streamlit shows "No video" | Allow camera access in the browser, then click *Start* on the video widget again. |
| Predictions are always `?` | You haven't trained a model yet — see **Setup step 3**. |

## License

MIT (see `LICENSE`).
