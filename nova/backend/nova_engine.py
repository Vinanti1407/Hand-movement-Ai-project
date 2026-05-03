"""Nova Engine - Main orchestrator for the voice assistant."""

import threading
from typing import Optional

from nova.backend.core.speech_recognition import SpeechRecognizer
from nova.backend.core.text_to_speech import TextToSpeech
from nova.backend.core.language_detector import LanguageDetector
from nova.backend.core.command_parser import CommandParser
from nova.backend.modules.system_control import SystemController
from nova.backend.modules.file_manager import FileManager
from nova.backend.modules.web_assistant import WebAssistant
from nova.backend.modules.memory import MemorySystem
from nova.backend.modules.developer_assistant import DeveloperAssistant
from nova.backend.modules.predictive_ai import PredictiveAI
from nova.backend.utils.responses import ResponseGenerator


class NovaEngine:
    """Central engine that coordinates all Nova modules."""

    def __init__(self, config: Optional[dict] = None):
        config = config or {}

        # Initialize core modules
        self.recognizer = SpeechRecognizer(
            model_size=config.get("whisper_model", "base"),
            use_whisper=config.get("use_whisper", True),
        )
        self.tts = TextToSpeech(
            engine=config.get("tts_engine", "gtts"),
            output_dir=config.get("audio_output_dir"),
        )
        self.language_detector = LanguageDetector()
        self.command_parser = CommandParser()

        # Initialize feature modules
        self.system_control = SystemController()
        self.file_manager = FileManager()
        self.web_assistant = WebAssistant()
        self.memory = MemorySystem(db_path=config.get("db_path"))
        self.developer = DeveloperAssistant()
        self.predictive_ai = PredictiveAI(self.memory)
        self.responses = ResponseGenerator()

        # State
        self._is_running = False
        self._stop_event = threading.Event()
        self._current_language = "en"

    def process_text_command(self, text: str, language: Optional[str] = None) -> dict:
        """Process a text command and return the response.

        Args:
            text: User's command text
            language: Language code (auto-detected if None)

        Returns:
            dict with 'response_text', 'audio_path', 'language', 'action_result'
        """
        # Detect language if not provided
        if language is None:
            detection = self.language_detector.detect_language(text)
            language = detection["language"]

        self._current_language = language

        # Parse the command
        command = self.command_parser.parse(text, language)
        if not command:
            response_text = self.responses.get_response("not_understood", language)
            return self._build_response(response_text, language)

        # Execute the command
        action_result = self._execute_command(command)

        # Generate response
        response_text = self._generate_response(command, action_result, language)

        # Log activity
        self.memory.log_activity(command["action"], text, language)

        return self._build_response(response_text, language, action_result)

    def _execute_command(self, command: dict) -> dict:
        """Execute a parsed command."""
        action = command["action"]
        params = command["params"]
        language = command.get("language", "en")

        handlers = {
            "open_app": lambda: self.system_control.open_application(params[0] if params else ""),
            "close_app": lambda: self.system_control.close_application(params[0] if params else ""),
            "create_folder": lambda: self.file_manager.create_folder(params[0] if params else "New Folder"),
            "delete_file": lambda: self.file_manager.delete_file(params[0] if params else ""),
            "search_file": lambda: self.file_manager.search_file(params[0] if params else ""),
            "shutdown": lambda: self.system_control.shutdown(),
            "restart": lambda: self.system_control.restart(),
            "volume_up": lambda: self.system_control.adjust_volume("up"),
            "volume_down": lambda: self.system_control.adjust_volume("down"),
            "play_music": lambda: self.system_control.open_application("music"),
            "check_battery": lambda: self.system_control.get_battery_status(),
            "set_reminder": lambda: self._handle_reminder(params, language),
            "search_web": lambda: self.web_assistant.search(params[0] if params else "", language),
            "generate_code": lambda: self.developer.generate_code(params[0] if params else "", language),
            "weather": lambda: self.web_assistant.get_weather(language=language),
            "remember": lambda: self._handle_remember(params),
            "organize_downloads": lambda: self.file_manager.organize_downloads(),
            "general_query": lambda: self._handle_general_query(params, language),
        }

        handler = handlers.get(action)
        if handler:
            try:
                return handler()
            except Exception as e:
                return {"success": False, "message": str(e)}

        return {"success": False, "message": "Unknown action"}

    def _handle_reminder(self, params: list, language: str) -> dict:
        """Handle reminder creation."""
        if len(params) >= 2:
            return self.memory.add_reminder(params[0], params[1], language)
        elif len(params) == 1:
            return self.memory.add_reminder(params[0], "", language)
        return {"success": False, "message": "Invalid reminder parameters"}

    def _handle_remember(self, params: list) -> dict:
        """Handle storing a preference."""
        if len(params) >= 2:
            return self.memory.store_preference(params[0], params[1])
        return {"success": False, "message": "Invalid preference parameters"}

    def _handle_general_query(self, params: list, language: str) -> dict:
        """Handle general queries by searching web or providing explanations."""
        query = params[0] if params else ""

        # Try developer explanations first
        explanation = self.developer.explain_topic(query, language)
        if explanation["success"]:
            return explanation

        # Fall back to web search
        return self.web_assistant.search(query, language)

    def _generate_response(self, command: dict, result: dict, language: str) -> str:
        """Generate a natural language response."""
        action = command["action"]
        params = command["params"]

        if action == "open_app":
            app_name = params[0] if params else "application"
            return self.responses.get_response("app_opened", language, app=app_name)
        elif action == "close_app":
            app_name = params[0] if params else "application"
            return self.responses.get_response("app_closed", language, app=app_name)
        elif action == "create_folder":
            name = params[0] if params else "folder"
            return self.responses.get_response("folder_created", language, name=name)
        elif action == "delete_file":
            name = params[0] if params else "file"
            return self.responses.get_response("file_deleted", language, name=name)
        elif action == "shutdown":
            return self.responses.get_response("shutdown_confirm", language)
        elif action == "restart":
            return self.responses.get_response("restart_confirm", language)
        elif action == "volume_up":
            return self.responses.get_response("volume_changed", language, direction="increased")
        elif action == "volume_down":
            return self.responses.get_response("volume_changed", language, direction="decreased")
        elif action == "play_music":
            return self.responses.get_response("music_playing", language)
        elif action == "organize_downloads":
            count = result.get("details", {}).get("total", 0) if result.get("success") else 0
            return self.responses.get_response("organized", language, count=count)
        elif action == "remember":
            return self.responses.get_response("preference_stored", language)

        # For other actions, use the result message
        return result.get("message", result.get("response", result.get("explanation", "")))

    def _build_response(self, text: str, language: str, action_result: Optional[dict] = None) -> dict:
        """Build a complete response dict."""
        audio_path = None
        if text:
            try:
                audio_path = self.tts.speak(text, language)
            except Exception:
                audio_path = None

        return {
            "response_text": text,
            "audio_path": audio_path,
            "language": language,
            "action_result": action_result,
        }

    def get_suggestions(self) -> list:
        """Get predictive AI suggestions."""
        return self.predictive_ai.get_suggestions(self._current_language)

    def get_system_info(self) -> dict:
        """Get current system information."""
        return self.system_control.get_system_info()

    def get_tasks(self) -> list:
        """Get user's tasks."""
        return self.memory.get_tasks()

    def get_reminders(self) -> list:
        """Get pending reminders."""
        return self.memory.get_pending_reminders()

    def get_activity_log(self, limit: int = 50) -> list:
        """Get recent activity log."""
        return self.memory.get_activity_log(limit)

    def check_due_reminders(self) -> list:
        """Check for reminders that are due."""
        due = self.memory.get_due_reminders()
        responses = []
        for reminder in due:
            lang = reminder.get("language", "en")
            text = self.responses.get_response("reminder_due", lang, message=reminder["message"])
            responses.append({"text": text, "language": lang, "reminder": reminder})
            self.memory.complete_reminder(reminder["id"])
        return responses
