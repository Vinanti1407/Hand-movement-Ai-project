"""Language Detection Module for Nova."""

from langdetect import detect, detect_langs, LangDetectException


class LanguageDetector:
    """Detects language from text input with support for English, Hindi, and Marathi."""

    SUPPORTED_LANGUAGES = {
        "en": "English",
        "hi": "Hindi",
        "mr": "Marathi",
    }

    # Hindi/Marathi specific Unicode ranges
    DEVANAGARI_RANGE = range(0x0900, 0x097F + 1)

    # Marathi-specific words/patterns
    MARATHI_INDICATORS = [
        "आहे", "करा", "उघड", "सांग", "काय", "म्हणजे",
        "नोव्हा", "तयार", "कर", "फोल्डर", "नवीन",
        "हवामान", "अंश", "सेल्सियस", "आज",
    ]

    # Hindi-specific words/patterns
    HINDI_INDICATORS = [
        "है", "करो", "खोलो", "बताओ", "क्या", "चलाओ",
        "नोवा", "मौसम", "आज", "बनाओ", "संगीत",
    ]

    def detect_language(self, text: str) -> dict:
        """Detect the language of input text.

        Args:
            text: Input text to analyze

        Returns:
            dict with 'language' code and 'confidence' score
        """
        if not text or not text.strip():
            return {"language": "en", "confidence": 0.0}

        # Check for Devanagari script
        has_devanagari = any(
            ord(char) in self.DEVANAGARI_RANGE for char in text
        )

        if has_devanagari:
            return self._detect_indic_language(text)

        # For non-Devanagari text, use langdetect
        return self._detect_with_langdetect(text)

    def _detect_indic_language(self, text: str) -> dict:
        """Distinguish between Hindi and Marathi for Devanagari text."""
        text_lower = text.lower()

        marathi_score = sum(
            1 for word in self.MARATHI_INDICATORS if word in text
        )
        hindi_score = sum(
            1 for word in self.HINDI_INDICATORS if word in text
        )

        if marathi_score > hindi_score:
            return {"language": "mr", "confidence": 0.85}
        elif hindi_score > marathi_score:
            return {"language": "hi", "confidence": 0.85}

        # Fallback to langdetect
        try:
            langs = detect_langs(text)
            for lang_prob in langs:
                if str(lang_prob.lang) in ("hi", "mr"):
                    return {
                        "language": str(lang_prob.lang),
                        "confidence": lang_prob.prob,
                    }
        except LangDetectException:
            pass

        # Default to Hindi for Devanagari
        return {"language": "hi", "confidence": 0.6}

    def _detect_with_langdetect(self, text: str) -> dict:
        """Use langdetect library for language detection."""
        try:
            detected = detect(text)
            langs = detect_langs(text)
            confidence = langs[0].prob if langs else 0.5

            # Map to supported languages
            if detected in self.SUPPORTED_LANGUAGES:
                return {"language": detected, "confidence": confidence}

            return {"language": "en", "confidence": confidence}
        except LangDetectException:
            return {"language": "en", "confidence": 0.5}
