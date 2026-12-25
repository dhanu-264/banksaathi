"""Conversation orchestration: safety -> active task -> rules -> LLM."""
import re
import uuid
from dataclasses import dataclass, field

from banking_tools import check_transaction, extract_transaction_id, register_complaint
from database import ComplaintDB
from knowledge_base import KnowledgeBase
from language import detect_language
from llm import LLMError, ask_llm
from responses import say
from safety import REDACTED, contains_secret, is_unsafe_reply, mask_numbers


@dataclass
class Reply:
    text: str
    speech: str
    language: str
    error: str | None = None  # technical detail shown in the UI


@dataclass
class Session:
    session_id: str = field(default_factory=lambda: uuid.uuid4().hex)
    language: str = "en"
    state: str = "idle"  # idle | await_tx | offer | description | tx | name | confirm
    complaint: dict = field(default_factory=dict)
    last_issue: str = ""
    history: list = field(default_factory=list)


def _rx(pattern):
    return re.compile(pattern, re.I)


YES = _rx(r"^\W*(yes|yeah|yep|haan?|han|haa|ji|sure|ok(ay)?|confirm|submit|please do|kar ?d(o|ijiye|ein|e)|हाँ|हां|जी|ठीक|कर दो|कर दीजिए)(?![\w\u0900-\u097F])")
NO = _rx(r"^\W*(no|nope|nah|nahin?|mat|don'?t|नहीं|नही|मत)(?![\w\u0900-\u097F])|\b(cancel|stop|rehne do)\b|रहने दो|रद्द")
SKIP = _rx(r"\b(skip|none|no id|nahi hai|don'?t have|pata nahi)\b|नहीं है|स्किप|पता नहीं")
GREETING = _rx(r"^\W*(hi|hello|hey|namaste|नमस्ते|हेलो|हैलो)(\s+(ji|bank\s?saathi))?\W*$")
FRAUD = _rx(r"fraud|scam|unauthori[sz]ed|hacked|stolen money|without my (permission|knowledge)|money (was )?stolen|धोखा|धोखाधड़ी|फ्रॉड|बिना पूछे|बिना मेरी|dhokha|bina (mere )?puche")
CARD = _rx(r"(lost|stolen|block|kho ?gaya|chori|hotlist).{0,30}card|card.{0,30}(lost|stolen|block|kho ?gaya|chori)|कार्ड.{0,30}(खो|चोरी|ब्लॉक)")
GUARANTEE = _rx(r"guarantee|promise|pakka|गारंटी|पक्का|वादा")
REFUND = _rx(r"refund|money back|wapas|reversal|रिफंड|वापस")
ACCOUNT = _rx(r"(my|mera|meri) (account )?(balance|statement|loan|account number)|balance (check|batao|bataiye)|(reset|change|unblock).{0,20}(my )?(pin|password|account)|close my account|मेरा बैलेंस|खाता बंद")
COMPLAINT = _rx(r"(register|file|raise|lodge|log|submit|make).{0,25}(complaint|ticket)|(complaint|shikayat).{0,25}(register|file|raise|darj|karni|karna|likh)|शिकायत.{0,20}(दर्ज|करनी|करना|लिख)")
INFO_QUESTION = _rx(r"^\W*(how|what|why|when|where)\b|kaise|kya hota|कैसे|क्या होता")
AWARENESS = _rx(r"^\W*(what is|how (do|can|to)( i| we)? (avoid|prevent|identify|spot))|kya hota|क्या होता")
MY_PROBLEM = _rx(r"(my|mera|meri|maine).{0,60}(fail|pending|stuck|debited|deducted|not (received|got)|kat|atak|nahi mil|successful dikha)|(paise|money|amount).{0,30}(kat|debited|deducted|nahi (mile|mila|pahunch))|(check|status).{0,30}(transaction|payment)|(transaction|payment).{0,30}status|(मेरा|मेरी|मेरे|मैंने).{0,60}(फेल|विफल|पेंडिंग|लंबित|अटक|कट|नहीं मिल)|पैसे (कट|नहीं मिले)")


class BankingAgent:
    def __init__(self, db: ComplaintDB | None = None, kb: KnowledgeBase | None = None, llm=ask_llm):
        self.db = db or ComplaintDB()
        self.kb = kb or KnowledgeBase()
        self.llm = llm

    def handle(self, user_text: str, session: Session) -> Reply:
        user_text = (user_text or "").strip()[:1000]
        previous = session.language
        session.language = detect_language(user_text, previous)

        if contains_secret(user_text):
            # The raw text is never stored or sent to the LLM.
            return self._finish(session, REDACTED, say("secret_warning", session.language))

        safe_text = mask_numbers(user_text)
        error = None
        try:
            result = self._route(safe_text, session)
        except LLMError as exc:
            error = str(exc)
            result = say("llm_error", session.language)
        except Exception as exc:  # e.g. database failure: keep the chat alive
            error = f"{type(exc).__name__}: {exc}"
            result = ("Something went wrong. Please try again.",) * 2
        return self._finish(session, safe_text, result, error)

    @staticmethod
    def _finish(session, user_text, result, error=None) -> Reply:
        text, speech = result
        session.history += [{"role": "user", "content": user_text}, {"role": "assistant", "content": text}]
        return Reply(text, speech, session.language, error)

    def _route(self, text: str, s: Session):
        lang = s.language
        tx_id = extract_transaction_id(text, expecting_id=s.state in ("await_tx", "tx"))

        # 1. Urgent topics interrupt any task in progress.
        if FRAUD.search(text) and s.state not in ("description", "confirm") and not AWARENESS.search(text):
            s.state, s.last_issue = "offer", text
            s.complaint = {}
            return say("fraud", lang)

        # 2. Continue an active complaint.
        if s.state in ("description", "tx", "name", "confirm"):
            return self._complaint_step(text, tx_id, s)

        # 3. Answer to "shall I register a complaint?"
        if s.state == "offer":
            if NO.search(text):
                s.state = "idle"
                return say("cancelled", lang)
            if YES.search(text) and len(text.split()) <= 6:
                return self._start_complaint(s, s.complaint.get("transaction_id"))
            s.state = "idle"

        # 4. Deterministic rules.
        if GREETING.search(text):
            return say("greeting", lang)
        if GUARANTEE.search(text) and REFUND.search(text):
            s.state, s.last_issue = "offer", text
            return say("no_guarantee", lang)
        if CARD.search(text):
            return say("card_block", lang)
        if ACCOUNT.search(text):
            s.state, s.last_issue = "offer", text
            return say("account_specific", lang)
        if COMPLAINT.search(text) and not INFO_QUESTION.search(text):
            return self._start_complaint(s, tx_id)
        if tx_id:
            if s.state != "await_tx":  # don't reuse an unrelated earlier issue
                s.last_issue = text if len(text.split()) > 4 else ""
            return self._lookup(tx_id, s)
        if MY_PROBLEM.search(text):
            s.state, s.last_issue = "await_tx", text
            return say("ask_tx_id", lang)
        if s.state == "await_tx":
            if NO.search(text) or SKIP.search(text):
                s.state = "offer"
                s.complaint = {}
                return say("unsupported", lang)
            s.state = "idle"

        # 5. Everything else goes to the LLM, grounded in retrieved sections.
        return self._ask_knowledge(text, s)

    def _ask_knowledge(self, text: str, s: Session):
        sections = self.kb.search(text) or self.kb.sections
        data = self.llm(text, s.history, sections, s.language)
        intent, answer = data.get("intent"), str(data.get("reply") or "").strip()
        if intent == "check_status":
            s.state, s.last_issue = "await_tx", text
            return say("ask_tx_id", s.language)
        if intent == "register_complaint":
            return self._start_complaint(s, None)
        speech = str(data.get("speech") or "").strip() or answer
        if intent not in ("faq", "smalltalk") or not answer or is_unsafe_reply(answer) or is_unsafe_reply(speech):
            s.state, s.last_issue = "offer", text
            s.complaint = {}
            return say("unsupported", s.language)
        return answer, speech

    def _lookup(self, tx_id: str, s: Session):
        record = check_transaction(tx_id)
        if not record["found"]:
            s.state = "await_tx"
            return say("tx_not_found", s.language, tx=record["transaction_id"])
        s.state, s.complaint = "offer", {"transaction_id": record["transaction_id"]}
        return say(f"tx_{record['status'].lower()}", s.language, tx=record["transaction_id"],
                   amount=record["amount"], payee=record["payee"], date=record["date"])

    def _start_complaint(self, s: Session, tx_id: str | None):
        s.complaint = {}
        if tx_id:
            record = check_transaction(tx_id)
            if record["found"]:
                existing = self.db.find_open(s.session_id, record["transaction_id"])
                if existing:
                    s.state = "idle"
                    return say("duplicate", s.language, tx=tx_id, ref=existing["reference"])
                s.complaint["transaction_id"] = record["transaction_id"]
        if s.last_issue:
            s.complaint["description"] = s.last_issue
        elif tx_id and "transaction_id" in s.complaint:
            status = check_transaction(tx_id)["status"]
            s.complaint["description"] = f"Problem with {status} demo transaction {tx_id}"
        return self._next_question(s)

    def _next_question(self, s: Session):
        c = s.complaint
        if "description" not in c:
            s.state = "description"
            return say("ask_description", s.language)
        if "transaction_id" not in c:
            s.state = "tx"
            return say("ask_tx_optional", s.language)
        if "name" not in c:
            s.state = "name"
            return say("ask_name", s.language)
        s.state = "confirm"
        return say("confirm", s.language, name=c["name"], tx=c["transaction_id"] or "-",
                   description=c["description"].rstrip(" .।"))

    def _complaint_step(self, text: str, tx_id: str | None, s: Session):
        lang, c = s.language, s.complaint
        is_cancel = bool(re.search(r"\b(cancel|stop|rehne do)\b|रद्द|रहने दो", text, re.I))
        if is_cancel or (s.state == "confirm" and NO.search(text)):
            self._reset(s)
            return say("cancelled", lang)

        if s.state == "description":
            if len(text) < 5:
                return say("ask_description", lang)
            c["description"] = text
            if tx_id and check_transaction(tx_id)["found"]:
                c["transaction_id"] = tx_id
        elif s.state == "tx":
            if tx_id:
                if not check_transaction(tx_id)["found"]:
                    return say("tx_not_found", lang, tx=tx_id)
                c["transaction_id"] = tx_id
            elif SKIP.search(text) or NO.search(text):
                c["transaction_id"] = None
            else:
                return say("ask_tx_optional", lang)
        elif s.state == "name":
            name = re.sub(r"^\s*(my name is|i am|mera naam|naam|मेरा नाम)\s+|\s+(hai|है)\s*[.।]?$", "",
                          text, flags=re.I).strip(" .।")
            if not name or len(name) > 40 or "?" in name or len(name.split()) > 4:
                return say("ask_name", lang)
            c["name"] = name
        elif s.state == "confirm":
            if not YES.search(text):
                return say("confirm_again", lang)
            if c.get("transaction_id"):
                existing = self.db.find_open(s.session_id, c["transaction_id"])
                if existing:
                    self._reset(s)
                    return say("duplicate", lang, tx=existing["transaction_id"], ref=existing["reference"])
            ref = register_complaint(self.db, s.session_id, c["name"], c["description"], c["transaction_id"])
            self._reset(s)
            return say("registered", lang, ref=ref)
        return self._next_question(s)

    @staticmethod
    def _reset(s: Session):
        s.state, s.complaint, s.last_issue = "idle", {}, ""
