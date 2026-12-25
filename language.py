"""Lightweight language detection and text normalisation for Hindi / English / Hinglish."""
import re

LANGS = ("en", "hi", "hinglish")

HINGLISH_WORDS = {
    "hai", "hain", "hoon", "hu", "mera", "meri", "mere", "mujhe", "maine", "nahi", "nahin", "kya",
    "kyu", "kyun", "kaise", "kab", "kitne", "karna", "karo", "karu", "kare", "kar", "kiya", "gaya",
    "gayi", "gaye", "hua", "hui", "raha", "rahi", "paise", "paisa", "haan", "ji", "lekin", "aur",
    "bhai", "batao", "bataiye", "chahiye", "chahta", "chahti", "wala", "abhi", "kuch", "mila",
    "mile", "kat", "bhej", "bheja", "sakta", "sakte", "apna", "aap", "tha", "thi", "ko", "ka", "ki",
    "se", "mein", "shikayat", "theek", "thik",
}

DEVANAGARI = re.compile(r"[\u0900-\u097F]")
ARABIC_SCRIPT = re.compile(r"[\u0600-\u06FF]")


def detect_language(text: str, previous: str = "en") -> str:
    """Return 'hi', 'hinglish' or 'en'. Very short neutral replies keep the previous language."""
    if DEVANAGARI.search(text):
        return "hi"
    words = re.findall(r"[a-z]+", text.lower())
    hits = sum(w in HINGLISH_WORDS for w in words)
    if hits >= 2 or (hits == 1 and len(words) <= 3):
        return "hinglish"
    # Ignore IDs such as "TX1002" and one- or two-word replies such as "yes" or "ok".
    real_words = [w for w in words if w not in {"tx", "cmp", "ok", "okay", "yes", "no"}]
    if len(real_words) < 3:
        return previous
    return "en"
