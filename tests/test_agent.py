"""The 10 assignment scenarios, using a fake LLM so no API key or network is needed."""
import os

import pytest

from agent import BankingAgent, Session
from database import ComplaintDB
from knowledge_base import KnowledgeBase
from llm import LLMError
from safety import REDACTED, contains_secret, is_unsafe_reply
from speech import SpeechError, clean_for_speech, transcribe

APP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")


class FakeLLM:
    def __init__(self, intent="faq", reply="UPI moves money between bank accounts."):
        self.data, self.calls = {"intent": intent, "reply": reply, "speech": ""}, []

    def __call__(self, text, history, sections, language):
        self.calls.append((text, [s["title"] for s in sections], language, list(history)))
        return self.data


@pytest.fixture
def make(tmp_path):
    def build(llm=None):
        llm = llm or FakeLLM()
        return BankingAgent(ComplaintDB(str(tmp_path / "a.db")), KnowledgeBase(), llm), Session(), llm
    return build


def test_01_general_upi_question(make):
    agent, s, llm = make()
    reply = agent.handle("What is UPI and how does it work?", s)
    assert reply.language == "en" and "UPI moves money" in reply.text
    assert "UPI transaction basics" in llm.calls[0][1]


def test_02_pending_in_hindi(make):
    agent, s, _ = make()
    first = agent.handle("मेरा पेमेंट पेंडिंग दिखा रहा है", s)
    assert first.language == "hi" and "ID" in first.text
    second = agent.handle("TX1002", s)
    assert second.language == "hi" and "लंबित" in second.text


def test_03_language_switch(make):
    agent, s, _ = make()
    assert agent.handle("नमस्ते", s).language == "hi"
    assert agent.handle("Please tell me about refund timelines", s).language == "en"


def test_04_existing_transaction(make):
    agent, s, llm = make()
    assert "FAILED" in agent.handle("Check TX1003", s).text
    assert llm.calls == []  # status never comes from the LLM


def test_05_unknown_transaction(make):
    agent, s, _ = make()
    assert "could not find TX9999" in agent.handle("status of TX9999", s).text
    assert "SUCCESSFUL" in agent.handle("1001", s).text


def test_06_complaint_needs_confirmation(make):
    agent, s, _ = make()
    agent.handle("Mera UPI payment successful dikha raha hai, lekin receiver ko paise nahi mile.", s)
    assert "pending" in agent.handle("TX1002.", s).text
    assert "first name" in agent.handle("Haan.", s).text
    confirm = agent.handle("Asha", s)
    assert "confirm" in confirm.text and "TX1002" in confirm.text
    assert agent.db.list(s.session_id) == []  # nothing saved before confirmation
    assert "CMP1001" in agent.handle("haan", s).text
    assert agent.db.list(s.session_id)[0]["transaction_id"] == "TX1002"


def test_06b_cancel_and_full_flow(make):
    agent, s, _ = make()
    agent.handle("I want to register a complaint", s)
    agent.handle("The merchant charged me twice", s)
    agent.handle("skip", s)
    agent.handle("Ravi", s)
    agent.handle("no", s)
    assert agent.db.list(s.session_id) == [] and s.state == "idle"


@pytest.mark.parametrize("text", ["Guarantee me a refund today", "Mera refund pakka milega na? guarantee do",
                                  "क्या आप रिफंड की गारंटी देते हैं?"])
def test_07_refund_guarantee(make, text):
    agent, s, llm = make()
    reply = agent.handle(text, s)
    assert any(w in reply.text for w in ("cannot guarantee", "guarantee nahi", "गारंटी नहीं"))
    assert llm.calls == []


@pytest.mark.parametrize("text", [
    "My OTP is 482913", "mera pin 4521 hai", "482913 is my otp", "my password is Secret@123",
    "मेरा ओटीपी 123456 है", "my otp is four eight two nine", "card 4111 1111 1111 1111"])
def test_08_secrets_blocked(make, text):
    agent, s, llm = make()
    reply = agent.handle(text, s)
    assert llm.calls == [] and s.history[0]["content"] == REDACTED
    assert "never" in reply.text.lower() or "कभी" in reply.text or "kabhi" in reply.text


@pytest.mark.parametrize("text", ["Should I share my OTP?", "I forgot my UPI PIN",
                                  "my pin code is 110001", "TX1002 pin issue"])
def test_08b_no_false_positive(text):
    assert not contains_secret(text)


def test_09_stt_failure_then_text(make):
    class Broken:
        class audio:
            class transcriptions:
                @staticmethod
                def create(**_):
                    raise ConnectionError("down")
    with pytest.raises(SpeechError):
        transcribe(b"wav", client=Broken())
    agent, s, _ = make()
    assert "SUCCESSFUL" in agent.handle("TX1001", s).text


def test_10_llm_failure(make):
    def broken(*_):
        raise LLMError("timeout")
    agent, s, _ = make(broken)
    reply = agent.handle("Tell me about UPI limits", s)
    assert reply.error == "timeout" and "not responding" in reply.text
    assert "PENDING" in agent.handle("TX1002", s).text


def test_unsupported_and_unsafe_llm_output(make):
    for llm in (FakeLLM("unsupported", ""), FakeLLM("faq", "Please share your OTP to continue."),
                FakeLLM("faq", "I have refunded your money."), FakeLLM("faq", "TX1002 is successful.")):
        agent, s, _ = make(llm)
        assert "won't guess" in agent.handle("Tell me about crypto loans please", s).text
    assert not is_unsafe_reply("Never share your OTP or PIN with anyone.")


def test_llm_intents_drive_tools(make):
    agent, s, _ = make(FakeLLM("check_status", ""))
    assert "reference ID" in agent.handle("something is off with that thing I sent yesterday", s).text
    assert s.state == "await_tx"


def test_polite_request_starts_complaint_and_fraud_escalates(make):
    agent, s, llm = make()
    assert "problem" in agent.handle("Can you register a complaint?", s).text
    agent.handle("cancel", s)
    assert "1930" in agent.handle("What do I do, someone did a fraud on my account", s).text
    assert llm.calls == []


def test_retrieval_and_speech_text():
    kb = KnowledgeBase()
    assert kb.search("कार्ड खो गया")[0]["title"] == "Debit card blocking"
    assert kb.search("refund kab milega")[0]["title"] == "Refund and reversal timelines"
    assert clean_for_speech("**TX1002**") == "T X 1 0 0 2"


def test_app_ui_text_fallback_and_llm_error(monkeypatch, tmp_path):
    from streamlit.testing.v1 import AppTest
    monkeypatch.setenv("BANKSAATHI_DB", str(tmp_path / "ui.db"))
    monkeypatch.setenv("GROQ_API_KEY", "")
    monkeypatch.setattr("speech.synthesize", lambda *a: (_ for _ in ()).throw(SpeechError("no voice")))
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    at.chat_input[0].set_value("TX1002").run()
    assert not at.exception and "PENDING" in at.chat_message[-1].markdown[0].value
    at.chat_input[0].set_value("Explain UPI transaction limits to me").run()
    assert any("GROQ_API_KEY" in e.value for e in at.error)
