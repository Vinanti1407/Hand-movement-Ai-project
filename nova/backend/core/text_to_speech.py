"""Text-to-Speech Module with multilingual support."""

import os
import tempfile
import threading
from pathlib import Path
from typing import Optional

from gtts import gTTS

try:
    import pyttsx3
    PYTTSX3_AVAILABLE = True
except ImportError:
    PYTTSX3_AVAILABLE = False


class TextToSpeech:
    """Handles text-to-speech conversion with multilingual support."""

    LANGUAGE_MAP = {
        "en": {"gtts": "en", "name": "English"},
        "hi": {"gtts": "hi", "name": "Hindi"},
        "mr": {"gtts": "mr", "name": "Marathi"},
    }

    def __init__(self, engine: str = "gtts", output_dir: Optional[str] = None):
        self.engine = engine
        self.output_dir = output_dir or tempfile.gettempdir()
        self._pyttsx_engine = None
        self._lock = threading.Lock()
        Path(self.output_dir).mkdir(parents=True, exist_ok=True)

    def speak(self, text: str, language: str = "en") -> str:
        """Convert text to speech and return audio file path.

        Args:
            text: Text to speak
            language: Language code (en, hi, mr)

        Returns:
            Path to the generated audio file
        """
        if self.engine == "gtts":
            return self._speak_gtts(text, language)
        elif self.engine == "pyttsx3" and PYTTSX3_AVAILABLE:
            return self._speak_pyttsx3(text, language)
        return self._speak_gtts(text, language)

    def _speak_gtts(self, text: str, language: str) -> str:
        """Generate speech using gTTS (Google Text-to-Speech)."""
        lang_config = self.LANGUAGE_MAP.get(language, self.LANGUAGE_MAP["en"])
        gtts_lang = lang_config["gtts"]

        tts = gTTS(text=text, lang=gtts_lang, slow=False)
        output_path = os.path.join(
            self.output_dir, f"nova_speech_{language}.mp3"
        )
        tts.save(output_path)
        return output_path

    def _speak_pyttsx3(self, text: str, language: str) -> str:
        """Generate speech using pyttsx3 (offline)."""
        with self._lock:
            if self._pyttsx_engine is None:
                self._pyttsx_engine = pyttsx3.init()
                self._pyttsx_engine.setProperty("rate", 150)
                self._pyttsx_engine.setProperty("volume", 0.9)

            output_path = os.path.join(
                self.output_dir, f"nova_speech_{language}.wav"
            )
            self._pyttsx_engine.save_to_file(text, output_path)
            self._pyttsx_engine.runAndWait()
            return output_path

    def get_supported_languages(self) -> list:
        """Return list of supported languages."""
        return [
            {"code": code, "name": config["name"]}
            for code, config in self.LANGUAGE_MAP.items()
        ]
