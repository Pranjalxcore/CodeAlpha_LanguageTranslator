"""Translation logic: Google Translate through the free deep-translator library."""
import requests
from deep_translator import GoogleTranslator
from deep_translator.exceptions import TooManyRequests

MAX_CHARS = 4500

LANGUAGES = {
    "Arabic": "ar", "Bengali": "bn", "Chinese (Simplified)": "zh-CN",
    "Dutch": "nl", "English": "en", "French": "fr", "German": "de",
    "Gujarati": "gu", "Hindi": "hi", "Italian": "it", "Japanese": "ja",
    "Kannada": "kn", "Korean": "ko", "Malayalam": "ml", "Marathi": "mr",
    "Portuguese": "pt", "Punjabi": "pa", "Russian": "ru", "Spanish": "es",
    "Tamil": "ta", "Telugu": "te", "Turkish": "tr", "Urdu": "ur",
}


class TranslationError(Exception):
    """An error with a message that is safe to show to the user."""


def translate_text(text, target, source=None):
    """Translate text. source=None lets Google detect the language."""
    if not text or not text.strip():
        raise TranslationError("Enter some text to translate.")
    if len(text) > MAX_CHARS:
        raise TranslationError(f"Keep the text under {MAX_CHARS} characters.")
    if source == target:
        raise TranslationError("Choose two different languages.")

    try:
        translator = GoogleTranslator(source=source or "auto", target=target)
        translated = translator.translate(text.strip())
    except TooManyRequests:
        raise TranslationError("Too many requests. Wait a little and try again.")
    except requests.ConnectionError:
        raise TranslationError("Network error. Check your internet connection.")
    except Exception:  # the library raises several unrelated error types
        raise TranslationError("Translation failed. Try again.")

    if not translated:
        raise TranslationError("No translation was returned. Try again.")
    return translated, source
