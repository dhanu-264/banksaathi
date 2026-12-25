"""Speech-to-text (Groq Whisper) and text-to-speech (gTTS)."""
import io
import os
import re

from language import ARABIC_SCRIPT

DEFAULT_STT_MODEL = "whisper-large-v3-turbo"


class SpeechError(Exception):
    pass


def transcribe(audio_bytes: bytes, language: str | None = None, client=None) -> str:
    """language: None (auto-detect), 'hi' or 'en'."""
    if not audio_bytes:
        raise SpeechError("The recording is empty. Please record again.")
    try:
        if client is None:
            if not os.getenv("GROQ_API_KEY"):
                raise SpeechError("GROQ_API_KEY is not set, so voice input is unavailable.")
            from groq import Groq

            client = Groq(api_key=os.getenv("GROQ_API_KEY"), timeout=90, max_retries=3)

        def run(lang):
            options = {"language": lang} if lang else {}
            return client.audio.transcriptions.create(
                file=("speech.wav", audio_bytes),
                model=os.getenv("GROQ_STT_MODEL", DEFAULT_STT_MODEL),
                response_format="verbose_json",
                temperature=0,
                prompt="Banking support call about UPI, refund, complaint, transaction ID TX1002.",
                **options,
            )

        result = run(language)
        # Spoken Hindi is sometimes auto-detected as Urdu; retry as Hindi to get Devanagari.
        if not language and ARABIC_SCRIPT.search(result.text or ""):
            result = run("hi")
    except SpeechError:
        raise
    except Exception as exc:
        raise SpeechError(f"Transcription failed ({type(exc).__name__}).") from exc

    text = (result.text or "").strip()
    segments = getattr(result, "segments", None) or []
    probs = [s["no_speech_prob"] if isinstance(s, dict) else s.no_speech_prob for s in segments]
    if not text or (probs and min(probs) > 0.8):  # Whisper can invent words from silence
        raise SpeechError("I could not hear any speech. Please try again or type your message.")
    return text


def clean_for_speech(text: str) -> str:
    """Make IDs and markdown sound natural: 'TX1002' is read as 'T X 1 0 0 2'."""
    text = re.sub(
        r"\b(TX|CMP)\s?(\d+)",
        lambda m: f"{' '.join(m.group(1))} {' '.join(m.group(2))}",
        text,
    )
    return re.sub(r"[*_`#>]", "", text).strip()


def synthesize(text: str, language: str = "en") -> bytes:
    """Return MP3 bytes. Text containing Devanagari uses the Hindi voice, otherwise Indian English."""
    try:
        from gtts import gTTS

        hindi = language == "hi" or bool(re.search(r"[\u0900-\u097F]", text))
        buffer = io.BytesIO()
        gTTS(
            text=clean_for_speech(text),
            lang="hi" if hindi else "en",
            tld="com" if hindi else "co.in",
            timeout=10,
        ).write_to_fp(buffer)
        return buffer.getvalue()
    except Exception as exc:
        raise SpeechError(f"Voice reply unavailable ({type(exc).__name__}). The text reply is shown.") from exc