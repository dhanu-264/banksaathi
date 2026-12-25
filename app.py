"""BankSaathi Streamlit UI. Run with: streamlit run app.py"""
import hashlib
import os

import streamlit as st
from dotenv import load_dotenv

from agent import BankingAgent, Session
from banking_tools import DEMO_TRANSACTIONS, check_transaction, register_complaint
from speech import SpeechError, synthesize, transcribe

load_dotenv()
st.set_page_config(page_title="BankSaathi", page_icon="🏦", layout="centered")

# Streamlit Community Cloud provides secrets instead of a .env file.
try:
    for key in ("GROQ_API_KEY", "GROQ_MODEL", "GROQ_STT_MODEL"):
        if key in st.secrets:
            os.environ[key] = str(st.secrets[key])
except Exception:  # no secrets file locally
    pass


@st.cache_resource
def get_agent() -> BankingAgent:
    return BankingAgent()


agent = get_agent()
state = st.session_state
state.setdefault("session", Session())
state.setdefault("audio", None)
state.setdefault("last_audio_hash", None)
state.setdefault("notice", None)
session: Session = state.session

st.title("🏦 BankSaathi")
st.caption("Your Hindi-English Banking Voice Assistant")
st.warning("**Demo only.** Not a real bank. All transactions are fictional demo data. "
           "Never enter an OTP, PIN, password, CVV, card or account number.", icon="⚠️")

with st.sidebar:
    st.header("Settings")
    voice_on = st.toggle("Speak replies", value=True)
    mic_language = st.selectbox("Microphone language", ["Auto", "Hindi", "English"],
                                help="Auto is best for mixed speech. Pick one if transcription is wrong.")
    st.markdown("**Demo transaction IDs**")
    st.code("\n".join(f"{k}  {v['status']}" for k, v in DEMO_TRANSACTIONS.items()), language=None)
    if st.button("New conversation", width="stretch"):
        # Keep the session_id so this visitor's complaint history stays visible.
        state.session = Session(session_id=session.session_id)
        state.audio = state.notice = None
        st.rerun()
    if not os.getenv("GROQ_API_KEY"):
        st.error("GROQ_API_KEY is missing: voice input and general questions are off.")


def process(user_text: str):
    with st.spinner("BankSaathi is thinking..."):
        reply = agent.handle(user_text, session)
    state.audio = None
    state.notice = f"AI service error: {reply.error}" if reply.error else None
    if voice_on:
        try:
            with st.spinner("Preparing voice reply..."):
                state.audio = synthesize(reply.speech, reply.language)
        except SpeechError as exc:
            state.notice = " ".join(filter(None, [state.notice, str(exc)]))


chat_tab, lookup_tab, complaint_tab, history_tab = st.tabs(
    ["💬 Assistant", "🔎 Transaction lookup", "📝 Register complaint", "📋 Complaint history"])

with chat_tab:
    conversation = st.container(height=420)
    player = st.container()

    recording = st.audio_input("🎙️ Record your question (Hindi, English or Hinglish)")
    typed = st.chat_input("...or type here: 'TX1002' / 'मेरा पेमेंट अटक गया है'")

    incoming = typed
    if recording is not None:
        data = recording.getvalue()
        digest = hashlib.sha256(data).hexdigest()
        if digest != state.last_audio_hash:  # each recording is processed once
            state.last_audio_hash = digest
            try:
                with st.spinner("Listening..."):
                    incoming = transcribe(data, {"Hindi": "hi", "English": "en"}.get(mic_language))
            except SpeechError as exc:
                state.notice, state.audio = f"{exc} You can type your message below.", None
    if incoming:
        process(incoming)

    with conversation:
        if not session.history:
            st.chat_message("assistant").write("Namaste! Ask me in Hindi, English or Hinglish.")
        for message in session.history:
            st.chat_message(message["role"]).write(message["content"])
    with player:
        if state.notice:
            st.error(state.notice)
        if state.audio:
            st.audio(state.audio, format="audio/mp3", autoplay=bool(incoming))

with lookup_tab:
    st.subheader("Check a demo transaction")
    with st.form("lookup"):
        tx_input = st.text_input("Transaction reference ID", placeholder="TX1001")
        submitted = st.form_submit_button("Check status")
    if submitted:
        record = check_transaction(tx_input)
        if not record["found"]:
            st.error("Not found in the demo records. Try TX1001 to TX1004.")
        else:
            box = {"SUCCESS": st.success, "PENDING": st.warning, "FAILED": st.error}[record["status"]]
            box(f"**{record['transaction_id']} — {record['status']}** (demo data)")
            st.write(f"Amount: ₹{record['amount']} · Payee: {record['payee']} · Date: {record['date']}")

with complaint_tab:
    st.subheader("Register a demo complaint")
    with st.form("complaint", clear_on_submit=False):
        name = st.text_input("First name", max_chars=60)
        tx = st.text_input("Transaction ID (optional)", placeholder="TX1003")
        description = st.text_area("What went wrong?", max_chars=500)
        confirmed = st.checkbox("I confirm these details and they contain no sensitive information")
        send = st.form_submit_button("Submit complaint")
    if send:
        if not confirmed:
            st.error("Please tick the confirmation box first.")
        else:
            try:
                ref = register_complaint(agent.db, session.session_id, name, description, tx)
                st.success(f"Registered. Your reference number is **{ref}**.")
            except ValueError as exc:
                st.error(str(exc))
            except Exception:
                st.error("Could not save the complaint. Please try again.")

# Rendered last so a complaint submitted in this run already appears.
with history_tab:
    st.subheader("Your complaints (this browser session)")
    complaints = agent.db.list(session.session_id)
    if not complaints:
        st.info("No complaints yet.")
    else:
        st.dataframe(
            [{"Reference": c["reference"], "Status": c["status"], "Name": c["name"],
              "Transaction": c["transaction_id"] or "-", "Issue": c["description"],
              "Created (UTC)": c["created_at"][:19].replace("T", " ")} for c in complaints],
            hide_index=True, width="stretch")
