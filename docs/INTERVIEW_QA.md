# 10 likely interview questions

**1. Walk me through one voice turn.**
The browser records WAV (`st.audio_input`). `speech.transcribe` sends it to Whisper. `agent.handle` runs safety, then any active task, then rules, then the LLM. The reply is converted to MP3 by gTTS and played. A hash of the audio stops Streamlit, which reruns the script on every interaction, from processing one recording twice.

**2. Why not let the LLM call tools itself?**
LLM function calling is flexible, but the model could submit without confirmation or pass a wrong ID. Here the model only returns an intent and a reply; code validates and acts. The trade-off is more hand-written routing. With many tools I would move to function calling and keep the confirmation gate in code.

**3. How do you prevent hallucinations?**
Statuses and reference numbers come only from code. The prompt limits facts to retrieved sections and offers an `unsupported` intent. `is_unsafe_reply` rejects secret requests, IDs and action claims. This lowers the risk but does not remove it; production needs an evaluation set and groundedness checks.

**4. Why BM25 instead of FAISS?**
There are seven short sections. BM25 is about 20 lines, needs no model download and is easy to debug. Its weakness is meaning across languages, handled here with Hindi and Hinglish keyword lines. For a large corpus I would use multilingual embeddings with FAISS.

**5. How does language handling work?**
Devanagari means Hindi. Common Hinglish words in Latin script mean Hinglish. Very short replies such as "TX1002" keep the previous language. Hinglish replies are spoken from a Devanagari version so the Hindi voice pronounces them properly. Whisper sometimes writes Hindi as Urdu, so that case is retried with `language="hi"`.

**6. How is sensitive data protected?**
Regex checks run first; a match is replaced before history, database or LLM. Long numbers are masked. Limits: patterns can miss cases, and audio reaches Groq before any text check. Production would need stronger PII detection, data agreements and Indian data residency review.

**7. How does the complaint flow work?**
It is a state machine: `description → tx → name → confirm`. `Session.state` holds the step and `Session.complaint` the fields; known fields are skipped. Only a "yes" in `confirm` writes to SQLite. Duplicate open complaints for one transaction are refused.

**8. What happens when the API fails?**
The Groq client has a timeout and one retry. Errors become `LLMError` or `SpeechError`, shown in the UI. Lookup and complaints do not depend on the LLM. If TTS fails the text still shows.

**9. How would you scale this to production?**
Separate the agent into an API service, move sessions to Redis and data to Postgres, add authentication, streaming STT/TTS with interruption, rate limits, audit logs, human handoff, and telephony integration.

**10. How would you measure quality?**
Word error rate on Hindi, English and Hinglish audio; intent accuracy; share of answers supported by the knowledge base; unsafe-response rate (target zero); task completion; escalation rate; end-to-end latency.
