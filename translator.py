"""Translation logic: a small client for the free MyMemory Translation API."""
import html

import requests

API_URL = "https://api.mymemory.translated.net/get"
MAX_CHARS = 1000
MAX_BYTES = 500  # MyMemory's limit for one request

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


def split_text(text):
    """Split text into pieces of at most MAX_BYTES, preferably at spaces."""
    chunks, current = [], ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if len(candidate.encode("utf-8")) <= MAX_BYTES:
            current = candidate
            continue
        if current:
            chunks.append(current)
        current = ""
        for char in word:  # a very long word, or text without spaces
            if len((current + char).encode("utf-8")) > MAX_BYTES:
                chunks.append(current)
                current = ""
            current += char
    return chunks + [current] if current else chunks


def translate_text(text, target, source=None):
    """Translate text. source=None lets the service detect the language.

    Returns (translated_text, source_language_code).
    """
    if not text or not text.strip():
        raise TranslationError("Enter some text to translate.")
    if len(text) > MAX_CHARS:
        raise TranslationError(f"Keep the text under {MAX_CHARS} characters.")
    if source == target:
        raise TranslationError("Choose two different languages.")

    parts, detected = [], source
    for chunk in split_text(text):
        data = _request(chunk, f"{source or 'Autodetect'}|{target}")
        parts.append(html.unescape(data["translatedText"]))
        detected = detected or data.get("detectedLanguage")
    if detected and not detected.startswith("zh"):
        detected = detected.split("-")[0]
    return " ".join(parts), detected


def _request(chunk, pair):
    """Send one piece of text and return the responseData dictionary."""
    try:
        response = requests.get(API_URL, params={"q": chunk, "langpair": pair}, timeout=15)
    except requests.Timeout:
        raise TranslationError("The request timed out. Try again.")
    except requests.ConnectionError:
        raise TranslationError("Network error. Check your internet connection.")
    except requests.RequestException:
        raise TranslationError("The request could not be sent. Try again.")

    if response.status_code == 429:
        raise TranslationError("Daily free limit reached. Try again tomorrow.")
    try:
        body = response.json()
        status = int(body["responseStatus"])
        data = body["responseData"]
    except (ValueError, KeyError, TypeError):
        raise TranslationError(f"Unexpected response from the service (HTTP {response.status_code}).")
    if status != 200 or not data.get("translatedText"):
        detail = body.get("responseDetails") or "No details were returned."
        raise TranslationError(f"Translation failed: {detail}")
    return data
