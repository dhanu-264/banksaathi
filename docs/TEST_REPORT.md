# Test report (25 December 2026)

Run with `python -m pytest -q`: **45 passed**. The LLM is faked in these tests.

| # | Scenario | Result | How it was tested |
|---|---|---|---|
| 1 | English UPI question | Pass (routing and retrieval) | Fake LLM |
| 2 | Pending transaction in Hindi | Pass | Automated |
| 3 | Hindi to English switch | Pass | Automated |
| 4 | Existing transaction | Pass | Automated |
| 5 | Unknown transaction ID | Pass | Automated |
| 6 | Complaint registration, confirm and cancel | Pass | Automated, plus a browser run |
| 7 | Refund guarantee request | Pass (refused) | Automated, 3 languages |
| 8 | OTP / PIN shared | Pass (redacted, LLM not called) | Automated, 7 variants |
| 9 | STT fails, text fallback | Pass | Simulated failure |
| 10 | LLM fails | Pass (error shown, tools still work) | Simulated, and UI test with no key |

The UI was also run in a headless browser at desktop and phone widths.

## Not tested live
The build environment could not reach Groq or Google, so these are **unverified**: real Whisper transcription, real LLM answers, gTTS audio quality, and recording from a physical microphone. Follow "Check the live services" in the README and record results here.

## Limitations
- Turn-based: record, then reply. No streaming or interruption.
- Language detection and intent rules are keyword-based, so unusual phrasing can be missed or misread. The LLM catches some of these.
- Secret detection is pattern-based, not complete. In voice mode the audio reaches Groq before text can be checked, and Streamlit keeps the recording in the page until replaced.
- During a complaint, side questions are not answered; say "cancel" first.
- Fixed replies keep the user's own words for the complaint description (no translation).
- LLM output checks block known bad patterns; they do not prove every answer is grounded.
- No authentication. Complaint history is per browser session and is lost on page refresh.
- SQLite on Streamlit Cloud is temporary.
