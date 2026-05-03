"""Nova Configuration Module."""

import os
from pathlib import Path


class NovaConfig:
    """Central configuration for Nova assistant."""

    # Base directories
    HOME_DIR = Path.home()
    NOVA_DIR = HOME_DIR / ".nova"
    DATA_DIR = NOVA_DIR / "data"
    AUDIO_DIR = NOVA_DIR / "audio"
    LOGS_DIR = NOVA_DIR / "logs"

    # Backend settings
    BACKEND_HOST = os.environ.get("NOVA_HOST", "127.0.0.1")
    BACKEND_PORT = int(os.environ.get("NOVA_PORT", "5000"))
    DEBUG = os.environ.get("NOVA_DEBUG", "false").lower() == "true"

    # Speech Recognition
    WHISPER_MODEL = os.environ.get("NOVA_WHISPER_MODEL", "base")
    USE_WHISPER = os.environ.get("NOVA_USE_WHISPER", "true").lower() == "true"
    SAMPLE_RATE = 16000
    RECORD_DURATION = 5

    # Text-to-Speech
    TTS_ENGINE = os.environ.get("NOVA_TTS_ENGINE", "gtts")

    # Database
    DB_PATH = os.environ.get("NOVA_DB_PATH", str(NOVA_DIR / "memory.db"))

    # Supported languages
    LANGUAGES = {
        "en": {"name": "English", "tts_code": "en", "stt_code": "en-IN"},
        "hi": {"name": "Hindi", "tts_code": "hi", "stt_code": "hi-IN"},
        "mr": {"name": "Marathi", "tts_code": "mr", "stt_code": "mr-IN"},
    }

    # Wake words
    WAKE_WORDS = ["nova", "नोवा", "नोव्हा", "hey nova"]

    @classmethod
    def initialize(cls):
        """Create necessary directories."""
        for directory in [cls.NOVA_DIR, cls.DATA_DIR, cls.AUDIO_DIR, cls.LOGS_DIR]:
            directory.mkdir(parents=True, exist_ok=True)

    @classmethod
    def to_dict(cls) -> dict:
        """Export configuration as a dictionary."""
        return {
            "host": cls.BACKEND_HOST,
            "port": cls.BACKEND_PORT,
            "debug": cls.DEBUG,
            "whisper_model": cls.WHISPER_MODEL,
            "use_whisper": cls.USE_WHISPER,
            "tts_engine": cls.TTS_ENGINE,
            "db_path": cls.DB_PATH,
            "languages": cls.LANGUAGES,
        }
