"""Response generation utilities for multilingual output."""


class ResponseGenerator:
    """Generates natural language responses in supported languages."""

    RESPONSES = {
        "greeting": {
            "en": "Hello! I'm Nova, your AI desktop companion. How can I help you?",
            "hi": "नमस्ते! मैं नोवा हूं, आपका AI डेस्कटॉप सहायक। मैं आपकी कैसे मदद कर सकता हूं?",
            "mr": "नमस्कार! मी नोव्हा आहे, तुमचा AI डेस्कटॉप सहाय्यक. मी तुमची कशी मदत करू शकतो?",
        },
        "app_opened": {
            "en": "Opening {app} for you.",
            "hi": "{app} खोल रहा हूं।",
            "mr": "{app} उघडत आहे.",
        },
        "app_closed": {
            "en": "Closed {app}.",
            "hi": "{app} बंद कर दिया।",
            "mr": "{app} बंद केले.",
        },
        "folder_created": {
            "en": "Created folder '{name}'.",
            "hi": "फोल्डर '{name}' बना दिया।",
            "mr": "फोल्डर '{name}' तयार केला.",
        },
        "file_deleted": {
            "en": "Deleted '{name}'.",
            "hi": "'{name}' हटा दिया।",
            "mr": "'{name}' काढले.",
        },
        "reminder_set": {
            "en": "Reminder set: {message} at {time}.",
            "hi": "रिमाइंडर सेट: {time} पर {message}।",
            "mr": "रिमाइंडर सेट: {time} ला {message}.",
        },
        "reminder_due": {
            "en": "Reminder: {message}",
            "hi": "याद दिलाना: {message}",
            "mr": "आठवण: {message}",
        },
        "preference_stored": {
            "en": "Got it! I'll remember that.",
            "hi": "समझ गया! मैं याद रखूंगा।",
            "mr": "समजले! मी लक्षात ठेवतो.",
        },
        "shutdown_confirm": {
            "en": "Shutting down the computer.",
            "hi": "कंप्यूटर बंद कर रहा हूं।",
            "mr": "कंप्यूटर बंद करत आहे.",
        },
        "restart_confirm": {
            "en": "Restarting the computer.",
            "hi": "कंप्यूटर रीस्टार्ट कर रहा हूं।",
            "mr": "कंप्यूटर रीस्टार्ट करत आहे.",
        },
        "volume_changed": {
            "en": "Volume {direction}.",
            "hi": "वॉल्यूम {direction}।",
            "mr": "वॉल्यूम {direction}.",
        },
        "not_understood": {
            "en": "I didn't quite understand that. Could you please repeat?",
            "hi": "मुझे समझ नहीं आया। कृपया दोबारा कहें?",
            "mr": "मला समजले नाही. कृपया पुन्हा सांगा?",
        },
        "error": {
            "en": "Sorry, something went wrong. Please try again.",
            "hi": "माफ करें, कुछ गलत हुआ। कृपया फिर से कोशिश करें।",
            "mr": "माफ करा, काहीतरी चुकले. कृपया पुन्हा प्रयत्न करा.",
        },
        "music_playing": {
            "en": "Playing music for you.",
            "hi": "म्यूजिक चला रहा हूं।",
            "mr": "म्यूझिक लावत आहे.",
        },
        "organizing": {
            "en": "Organizing your downloads folder...",
            "hi": "आपका डाउनलोड्स फोल्डर व्यवस्थित कर रहा हूं...",
            "mr": "तुमचा डाउनलोड्स फोल्डर व्यवस्थित करत आहे...",
        },
        "organized": {
            "en": "Done! Organized {count} files into categories.",
            "hi": "हो गया! {count} फाइलें श्रेणियों में व्यवस्थित कर दीं।",
            "mr": "झाले! {count} फाइल्स श्रेणींमध्ये व्यवस्थित केल्या.",
        },
    }

    def get_response(self, key: str, language: str = "en", **kwargs) -> str:
        """Get a localized response string.

        Args:
            key: Response template key
            language: Language code (en, hi, mr)
            **kwargs: Format parameters

        Returns:
            Formatted response string
        """
        templates = self.RESPONSES.get(key, {})
        template = templates.get(language, templates.get("en", ""))
        try:
            return template.format(**kwargs)
        except (KeyError, IndexError):
            return template
