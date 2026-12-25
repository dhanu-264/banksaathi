# 🏦 BankSaathi: Hindi-English Banking Voice Assistant

A demo voice agent for banking support in Hindi, English and Hinglish. **All data is fictional. It is not connected to any bank.**

## Architecture

```
 Mic (st.audio_input) ──► speech.transcribe (Groq Whisper) ──┐
 Text box ───────────────────────────────────────────────────┤
                                                             ▼
                              agent.BankingAgent.handle
   1. safety.py      secret detected? warn, redact, stop (never reaches the LLM)
   2. active task    complaint: description → txn ID → name → CONFIRM → save
   3. rules          fraud, card block, refund guarantee, TX lookup, problems
   4. LLM fallback   knowledge_base.py (BM25 top 3) → llm.py (Groq, JSON output)
                     → safety.is_unsafe_reply() checks the answer
                                                             │
        banking_tools.py ◄──► database.py (SQLite)           ▼
                              text reply + speech.synthesize (gTTS) → audio player
```

**Key design decision:** the LLM understands free-form language and words knowledge-base answers. Python decides everything that must not be wrong: secrets, transaction status, and whether a complaint is saved.

## Project structure

| File | Purpose |
|---|---|
| `app.py` | Streamlit UI (chat, lookup, complaint form, history) |
| `agent.py` | Conversation routing and complaint state machine |
| `llm.py` | Groq chat call and system prompt |
| `speech.py` | Speech-to-text and text-to-speech |
| `safety.py` | Secret detection, masking, LLM output checks |
| `language.py` | Hindi / English / Hinglish detection |
| `responses.py` | Fixed replies in three language styles |
| `banking_tools.py` | Demo transactions, ID parsing, complaint registration |
| `knowledge_base.py`, `data/banking_faq.txt` | Retrieval and content |
| `database.py` | SQLite persistence |
| `tests/` | Automated tests |

FastAPI and FAISS were left out on purpose: one Streamlit process is enough, and seven short sections do not need embeddings.

## Setup

Needs Python 3.10 or newer. Run these inside the `bank-saathi` folder.

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```
**Windows (PowerShell)**
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

### Get a Groq API key
1. Sign in at https://console.groq.com
2. Open **API Keys** (https://console.groq.com/keys) and create a key.
3. Put it in `.env`: `GROQ_API_KEY=gsk_...`

gTTS needs no key, only internet access.

### Run and test
```bash
streamlit run app.py          # opens http://localhost:8501
python -m pytest -q           # no API key or internet needed
```

## Check the live services (do this first)

| Step | Expected |
|---|---|
| Type "What is the refund timeline for a failed UPI payment?" | Answer mentions T+1 and T+5, and audio plays |
| Record "मेरा पेमेंट अटक गया है" | Hindi transcript, then a request for the ID |
| Record "TX one zero zero two" | Pending status |
| Record a Hinglish sentence | Hinglish reply |
| Record silence | "I could not hear any speech" |

## Deploy on Streamlit Community Cloud

1. Create an empty GitHub repository, then from `bank-saathi`:
   ```bash
   git init
   git add .
   git status     # .env must NOT be listed
   git commit -m "BankSaathi demo"
   git branch -M main
   git remote add origin https://github.com/<you>/bank-saathi.git
   git push -u origin main
   ```
2. Go to https://share.streamlit.io, sign in with GitHub and choose **Create app**.
3. Pick the repository, branch `main`, main file `app.py`.
4. Under **Advanced settings → Secrets**, add:
   ```toml
   GROQ_API_KEY = "gsk_..."
   ```
5. Deploy, then repeat the live checks on the public URL.

Notes: the cloud filesystem is temporary, so complaints vanish on restart. Anyone with the link uses your Groq quota, so delete or rotate the key after the interview.

## Troubleshooting

| Problem | Fix |
|---|---|
| Microphone blocked | Click the lock or mic icon in the address bar, allow it, reload. Browsers allow the mic only on `localhost` or HTTPS, so a `http://192.168.x.x` address will not work. |
| No mic even when allowed | Check the OS privacy settings and close apps holding the mic. Typing always works. |
| `GROQ_API_KEY is not set` | Create `.env` beside `app.py` and restart Streamlit. |
| `AuthenticationError` (401) | Key is wrong or revoked. Create a new one. |
| `RateLimitError` (429) | Free-tier limit. Wait, or set `GROQ_MODEL=openai/gpt-oss-20b`. |
| Model not found / decommissioned | Groq retires models. Check https://console.groq.com/docs/models and update `.env`. |
| Voice reply unavailable | gTTS could not reach Google. Check network, VPN or firewall. |
| Audio does not autoplay | Browser policy. Press play. |
| Wrong transcription | Set **Microphone language** to Hindi or English. |
