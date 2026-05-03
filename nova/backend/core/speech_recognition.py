"""Speech Recognition Module using OpenAI Whisper and SpeechRecognition."""

import io
import tempfile
import threading
from pathlib import Path
from typing import Optional

import numpy as np
import sounddevice as sd
from scipy.io.wavfile import write as write_wav

try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False

import speech_recognition as sr


class SpeechRecognizer:
    """Handles speech-to-text conversion with multilingual support."""

    SUPPORTED_LANGUAGES = ["en", "hi", "mr"]
    SAMPLE_RATE = 16000
    RECORD_DURATION = 5  # seconds

    def __init__(self, model_size: str = "base", use_whisper: bool = True):
        self.use_whisper = use_whisper and WHISPER_AVAILABLE
        self.model_size = model_size
        self._model = None
        self._recognizer = sr.Recognizer()
        self._is_listening = False
        self._lock = threading.Lock()

    @property
    def model(self):
        """Lazy-load Whisper model."""
        if self._model is None and self.use_whisper:
            self._model = whisper.load_model(self.model_size)
        return self._model

    def record_audio(self, duration: Optional[float] = None) -> np.ndarray:
        """Record audio from microphone."""
        duration = duration or self.RECORD_DURATION
        audio_data = sd.rec(
            int(duration * self.SAMPLE_RATE),
            samplerate=self.SAMPLE_RATE,
            channels=1,
            dtype="float32",
        )
        sd.wait()
        return audio_data.flatten()

    def transcribe_audio(self, audio: np.ndarray) -> dict:
        """Transcribe audio to text with language detection.

        Returns:
            dict with keys: 'text', 'language', 'confidence'
        """
        if self.use_whisper:
            return self._transcribe_whisper(audio)
        return self._transcribe_google(audio)

    def _transcribe_whisper(self, audio: np.ndarray) -> dict:
        """Transcribe using OpenAI Whisper."""
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            temp_path = f.name
            scaled = (audio * 32767).astype(np.int16)
            write_wav(temp_path, self.SAMPLE_RATE, scaled)

        result = self.model.transcribe(
            temp_path,
            language=None,  # auto-detect
            task="transcribe",
        )

        Path(temp_path).unlink(missing_ok=True)

        detected_lang = result.get("language", "en")
        lang_map = {"english": "en", "hindi": "hi", "marathi": "mr"}
        language = lang_map.get(detected_lang, detected_lang)

        return {
            "text": result["text"].strip(),
            "language": language,
            "confidence": 0.9,
        }

    def _transcribe_google(self, audio: np.ndarray) -> dict:
        """Fallback transcription using Google Speech Recognition."""
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            temp_path = f.name
            scaled = (audio * 32767).astype(np.int16)
            write_wav(temp_path, self.SAMPLE_RATE, scaled)

        with sr.AudioFile(temp_path) as source:
            audio_data = self._recognizer.record(source)

        Path(temp_path).unlink(missing_ok=True)

        # Try each language
        for lang in ["en-IN", "hi-IN", "mr-IN"]:
            try:
                text = self._recognizer.recognize_google(audio_data, language=lang)
                lang_code = lang.split("-")[0]
                return {"text": text, "language": lang_code, "confidence": 0.8}
            except (sr.UnknownValueError, sr.RequestError):
                continue

        return {"text": "", "language": "en", "confidence": 0.0}

    def listen_continuous(self, callback, stop_event: threading.Event):
        """Continuously listen and call callback with transcription results."""
        self._is_listening = True
        while not stop_event.is_set() and self._is_listening:
            try:
                audio = self.record_audio(duration=3)
                if np.max(np.abs(audio)) > 0.01:  # silence threshold
                    result = self.transcribe_audio(audio)
                    if result["text"]:
                        callback(result)
            except Exception:
                continue

    def stop_listening(self):
        """Stop continuous listening."""
        self._is_listening = False
