"""Predictive AI Module - Learns user habits and suggests actions."""

from datetime import datetime
from typing import Optional

from nova.backend.modules.memory import MemorySystem


class PredictiveAI:
    """Predicts user actions based on learned habits and patterns."""

    SUGGESTION_TEMPLATES = {
        "en": "You usually {action} at this time. Should I do it for you?",
        "hi": "आप आमतौर पर इस समय {action} करते हैं। क्या मैं यह कर दूं?",
        "mr": "तुम्ही सहसा या वेळी {action} करता. मी ते करू का?",
    }

    ACTION_DESCRIPTIONS = {
        "en": {
            "open_app": "open {app}",
            "play_music": "play music",
            "check_battery": "check the battery",
        },
        "hi": {
            "open_app": "{app} खोलते",
            "play_music": "म्यूजिक चलाते",
            "check_battery": "बैटरी चेक करते",
        },
        "mr": {
            "open_app": "{app} उघडता",
            "play_music": "म्यूझिक लावता",
            "check_battery": "बॅटरी चेक करता",
        },
    }

    def __init__(self, memory: MemorySystem):
        self.memory = memory

    def get_suggestions(self, language: str = "en") -> list:
        """Get action suggestions based on current time and user habits.

        Returns:
            List of suggestion dicts with 'message' and 'action'
        """
        predictions = self.memory.get_predictions()
        suggestions = []

        template = self.SUGGESTION_TEMPLATES.get(language, self.SUGGESTION_TEMPLATES["en"])
        action_descs = self.ACTION_DESCRIPTIONS.get(language, self.ACTION_DESCRIPTIONS["en"])

        for pred in predictions:
            action = pred["action"]
            app_name = pred.get("app_name", "")

            desc = action_descs.get(action, action)
            if "{app}" in desc:
                desc = desc.format(app=app_name or "the application")

            suggestion = {
                "message": template.format(action=desc),
                "action": action,
                "app_name": app_name,
                "confidence": min(pred["frequency"] / 10, 1.0),
            }
            suggestions.append(suggestion)

        return suggestions

    def should_suggest(self) -> bool:
        """Check if there are any habits worth suggesting right now."""
        predictions = self.memory.get_predictions()
        return len(predictions) > 0
