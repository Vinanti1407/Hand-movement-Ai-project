"""Command Parser - Parses voice commands in English, Hindi, and Marathi."""

import re
from typing import Optional


class CommandParser:
    """Parses multilingual voice commands into structured actions."""

    # Wake word variations
    WAKE_WORDS = ["nova", "नोवा", "नोव्हा", "hey nova"]

    # Command mappings for each language
    COMMANDS = {
        "open_app": {
            "en": [r"open\s+(.+)", r"launch\s+(.+)", r"start\s+(.+)"],
            "hi": [r"(.+)\s+खोलो", r"(.+)\s+चालू करो", r"(.+)\s+शुरू करो"],
            "mr": [r"(.+)\s+उघड", r"(.+)\s+चालू कर", r"(.+)\s+सुरू कर"],
        },
        "close_app": {
            "en": [r"close\s+(.+)", r"quit\s+(.+)", r"exit\s+(.+)"],
            "hi": [r"(.+)\s+बंद करो"],
            "mr": [r"(.+)\s+बंद कर"],
        },
        "create_folder": {
            "en": [
                r"create\s+(?:a\s+)?folder\s+(?:called\s+|named\s+)?(.+)",
                r"make\s+(?:a\s+)?folder\s+(?:called\s+|named\s+)?(.+)",
            ],
            "hi": [r"(?:नया\s+)?फोल्डर\s+बनाओ\s+(.+)", r"(.+)\s+नाम\s+का\s+फोल्डर\s+बनाओ"],
            "mr": [r"(?:नवीन\s+)?फोल्डर\s+तयार\s+कर\s+(.+)", r"(.+)\s+नावाचा\s+फोल्डर\s+तयार\s+कर"],
        },
        "delete_file": {
            "en": [r"delete\s+(?:file\s+)?(.+)", r"remove\s+(?:file\s+)?(.+)"],
            "hi": [r"(.+)\s+(?:फाइल\s+)?डिलीट\s+करो", r"(.+)\s+(?:फाइल\s+)?हटाओ"],
            "mr": [r"(.+)\s+(?:फाइल\s+)?डिलीट\s+कर", r"(.+)\s+(?:फाइल\s+)?काढ"],
        },
        "search_file": {
            "en": [r"search\s+(?:for\s+)?(?:file\s+)?(.+)", r"find\s+(?:file\s+)?(.+)"],
            "hi": [r"(.+)\s+(?:फाइल\s+)?खोजो", r"(.+)\s+(?:फाइल\s+)?ढूंढो"],
            "mr": [r"(.+)\s+(?:फाइल\s+)?शोध", r"(.+)\s+(?:फाइल\s+)?शोधा"],
        },
        "shutdown": {
            "en": [r"shutdown\s*(?:computer|system|pc)?", r"turn\s+off\s*(?:computer|system|pc)?"],
            "hi": [r"(?:कंप्यूटर\s+)?बंद\s+करो", r"शटडाउन\s+करो"],
            "mr": [r"(?:कंप्यूटर\s+)?बंद\s+कर", r"शटडाउन\s+कर"],
        },
        "restart": {
            "en": [r"restart\s*(?:computer|system|pc)?", r"reboot"],
            "hi": [r"(?:कंप्यूटर\s+)?रीस्टार्ट\s+करो"],
            "mr": [r"(?:कंप्यूटर\s+)?रीस्टार्ट\s+कर"],
        },
        "volume_up": {
            "en": [r"(?:increase|raise|turn\s+up)\s+(?:the\s+)?volume"],
            "hi": [r"(?:आवाज|वॉल्यूम)\s+बढ़ाओ"],
            "mr": [r"(?:आवाज|वॉल्यूम)\s+वाढव"],
        },
        "volume_down": {
            "en": [r"(?:decrease|lower|turn\s+down)\s+(?:the\s+)?volume"],
            "hi": [r"(?:आवाज|वॉल्यूम)\s+कम\s+करो"],
            "mr": [r"(?:आवाज|वॉल्यूम)\s+कमी\s+कर"],
        },
        "play_music": {
            "en": [r"play\s+music", r"play\s+song"],
            "hi": [r"(?:म्यूजिक|संगीत|गाना)\s+चलाओ"],
            "mr": [r"(?:म्यूजिक|संगीत|गाणे)\s+लाव", r"(?:म्यूजिक|संगीत|गाणे)\s+चालू\s+कर"],
        },
        "check_battery": {
            "en": [r"(?:check|what.s)\s+(?:the\s+)?battery"],
            "hi": [r"बैटरी\s+(?:कितनी|चेक)", r"बैटरी\s+बताओ"],
            "mr": [r"बॅटरी\s+(?:किती|चेक)", r"बॅटरी\s+सांग"],
        },
        "set_reminder": {
            "en": [r"remind\s+me\s+(?:to\s+)?(.+)\s+at\s+(.+)"],
            "hi": [r"(.+)\s+(?:के\s+लिए\s+)?(?:रिमाइंडर|याद)\s+(?:दिलाओ|करो)\s+(.+)\s+बजे"],
            "mr": [r"(.+)\s+(?:साठी\s+)?(?:रिमाइंडर|आठवण)\s+कर\s+(.+)\s+वाजता"],
        },
        "search_web": {
            "en": [r"search\s+(?:for\s+|the\s+web\s+for\s+)?(.+)", r"(?:what\s+is|explain)\s+(.+)"],
            "hi": [r"(.+)\s+(?:के\s+बारे\s+में\s+)?(?:बताओ|खोजो)", r"(.+)\s+क्या\s+है"],
            "mr": [r"(.+)\s+(?:बद्दल\s+)?(?:सांग|शोध)", r"(.+)\s+म्हणजे\s+काय"],
        },
        "generate_code": {
            "en": [r"generate\s+(?:a\s+)?(?:python\s+)?code\s+(?:for\s+)?(.+)"],
            "hi": [r"(.+)\s+(?:के\s+लिए\s+)?कोड\s+(?:बनाओ|लिखो)"],
            "mr": [r"(.+)\s+(?:साठी\s+)?कोड\s+(?:तयार\s+कर|लिही)"],
        },
        "weather": {
            "en": [r"(?:what.s|how.s)\s+(?:the\s+)?weather", r"weather\s+(?:today|now)"],
            "hi": [r"(?:आज\s+(?:का\s+)?)?मौसम\s+(?:क्या\s+है|बताओ|कैसा\s+है)"],
            "mr": [r"(?:आज\s+)?हवामान\s+(?:काय\s+आहे|सांग|कसे\s+आहे)"],
        },
        "remember": {
            "en": [r"(?:remember|my\s+favorite)\s+(.+)\s+is\s+(.+)"],
            "hi": [r"(?:मेरा|मेरी)\s+(?:पसंदीदा\s+)?(.+)\s+(.+)\s+है"],
            "mr": [r"(?:माझा|माझी)\s+(?:आवडता\s+)?(.+)\s+(.+)\s+आहे"],
        },
        "organize_downloads": {
            "en": [r"organize\s+(?:my\s+)?downloads"],
            "hi": [r"डाउनलोड्स?\s+(?:व्यवस्थित|ऑर्गनाइज)\s+करो"],
            "mr": [r"डाउनलोड्स?\s+(?:व्यवस्थित|ऑर्गनाइज)\s+कर"],
        },
    }

    def parse(self, text: str, language: str = "en") -> Optional[dict]:
        """Parse a voice command into a structured action.

        Args:
            text: Transcribed text
            language: Detected language code

        Returns:
            dict with 'action', 'params', and 'raw_text' or None if not recognized
        """
        # Remove wake word
        cleaned = self._remove_wake_word(text)
        if not cleaned:
            return None

        # Try to match against command patterns
        for action, lang_patterns in self.COMMANDS.items():
            patterns = lang_patterns.get(language, lang_patterns.get("en", []))
            for pattern in patterns:
                match = re.search(pattern, cleaned, re.IGNORECASE)
                if match:
                    params = [g.strip() for g in match.groups()] if match.groups() else []
                    return {
                        "action": action,
                        "params": params,
                        "raw_text": text,
                        "language": language,
                    }

        # If no specific command matched, treat as general query
        return {
            "action": "general_query",
            "params": [cleaned],
            "raw_text": text,
            "language": language,
        }

    def _remove_wake_word(self, text: str) -> str:
        """Remove wake word from the beginning of text."""
        text_lower = text.lower().strip()
        for wake_word in self.WAKE_WORDS:
            if text_lower.startswith(wake_word):
                return text[len(wake_word):].strip()
            # Also check without case sensitivity for English
            if wake_word in text_lower[:15]:
                idx = text_lower.find(wake_word)
                return text[idx + len(wake_word):].strip()
        return text.strip()

    def is_wake_word(self, text: str) -> bool:
        """Check if text contains a wake word."""
        text_lower = text.lower().strip()
        return any(wake in text_lower for wake in self.WAKE_WORDS)
