"""Smart Web Assistant - Search and summarize information."""

import requests
from typing import Optional

try:
    import wikipedia
    WIKIPEDIA_AVAILABLE = True
except ImportError:
    WIKIPEDIA_AVAILABLE = False


class WebAssistant:
    """Searches the web and provides summarized information."""

    RESPONSE_TEMPLATES = {
        "en": {
            "found": "Here's what I found: {summary}",
            "not_found": "I couldn't find information about that.",
            "error": "Sorry, I encountered an error while searching.",
        },
        "hi": {
            "found": "यह रहा जो मुझे मिला: {summary}",
            "not_found": "मुझे इसके बारे में जानकारी नहीं मिली।",
            "error": "खोज करते समय कोई समस्या हुई।",
        },
        "mr": {
            "found": "मला हे सापडले: {summary}",
            "not_found": "मला याबद्दल माहिती सापडली नाही.",
            "error": "शोध करताना समस्या आली.",
        },
    }

    def __init__(self):
        self._session = requests.Session()
        self._session.headers.update({
            "User-Agent": "Nova Voice Assistant/1.0"
        })

    def search(self, query: str, language: str = "en") -> dict:
        """Search for information about a topic.

        Args:
            query: Search query
            language: Language for response

        Returns:
            dict with 'success', 'summary', 'response'
        """
        templates = self.RESPONSE_TEMPLATES.get(language, self.RESPONSE_TEMPLATES["en"])

        # Try Wikipedia first
        if WIKIPEDIA_AVAILABLE:
            result = self._search_wikipedia(query, language)
            if result:
                response = templates["found"].format(summary=result)
                return {"success": True, "summary": result, "response": response}

        # Fallback: use DuckDuckGo instant answer API
        result = self._search_duckduckgo(query)
        if result:
            response = templates["found"].format(summary=result)
            return {"success": True, "summary": result, "response": response}

        return {"success": False, "summary": "", "response": templates["not_found"]}

    def _search_wikipedia(self, query: str, language: str = "en") -> Optional[str]:
        """Search Wikipedia for information."""
        lang_map = {"en": "en", "hi": "hi", "mr": "mr"}
        wiki_lang = lang_map.get(language, "en")

        try:
            wikipedia.set_lang(wiki_lang)
            results = wikipedia.search(query, results=3)
            if not results:
                # Fallback to English Wikipedia
                wikipedia.set_lang("en")
                results = wikipedia.search(query, results=3)

            if results:
                page = wikipedia.page(results[0], auto_suggest=False)
                summary = wikipedia.summary(results[0], sentences=3)
                return summary
        except (wikipedia.exceptions.DisambiguationError, wikipedia.exceptions.PageError):
            pass
        except Exception:
            pass
        return None

    def _search_duckduckgo(self, query: str) -> Optional[str]:
        """Search using DuckDuckGo instant answer API."""
        try:
            response = self._session.get(
                "https://api.duckduckgo.com/",
                params={"q": query, "format": "json", "no_html": 1},
                timeout=5,
            )
            data = response.json()

            # Try abstract first
            if data.get("Abstract"):
                return data["Abstract"]
            # Try definition
            if data.get("Definition"):
                return data["Definition"]
            # Try related topics
            if data.get("RelatedTopics"):
                topics = data["RelatedTopics"]
                if topics and isinstance(topics[0], dict) and "Text" in topics[0]:
                    return topics[0]["Text"]
        except Exception:
            pass
        return None

    def get_weather(self, city: str = "Mumbai", language: str = "en") -> dict:
        """Get weather information for a city.

        Args:
            city: City name
            language: Language for response
        """
        try:
            response = self._session.get(
                f"https://wttr.in/{city}?format=j1",
                timeout=5,
            )
            data = response.json()
            current = data["current_condition"][0]

            temp_c = current["temp_C"]
            description = current["weatherDesc"][0]["value"]
            humidity = current["humidity"]
            wind = current["windspeedKmph"]

            # Format response based on language
            if language == "hi":
                msg = f"{city} में आज का मौसम: {temp_c}°C, {description}, नमी {humidity}%"
            elif language == "mr":
                msg = f"आज {city} मध्ये हवामान: {temp_c}°C, {description}, आर्द्रता {humidity}%"
            else:
                msg = f"Weather in {city}: {temp_c}°C, {description}, Humidity {humidity}%, Wind {wind} km/h"

            return {
                "success": True,
                "temperature": temp_c,
                "description": description,
                "humidity": humidity,
                "wind": wind,
                "message": msg,
            }
        except Exception as e:
            error_msgs = {
                "en": "Could not fetch weather information.",
                "hi": "मौसम की जानकारी नहीं मिल सकी।",
                "mr": "हवामान माहिती मिळू शकली नाही.",
            }
            return {
                "success": False,
                "message": error_msgs.get(language, error_msgs["en"]),
            }
