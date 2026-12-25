"""Deterministic safety rules. These run BEFORE the LLM and AFTER it."""
import re

SECRET_WORDS = r"(?:otp|o\.t\.p\.?|(?<!pin )pin(?!\s*code)|mpin|password|passcode|cvv|ओटीपी|पिन(?!\s*कोड)|पासवर्ड|सीवीवी)"
NUMBER_WORD = (r"(?:zero|one|two|three|four|five|six|seven|eight|nine|शून्य|एक|दो|तीन|चार|पांच|पाँच|छह|सात|आठ|नौ|"
               r"ek|do|teen|char|chaar|paanch|panch|chhe|che|saat|aath|nau)")
# Up to a few filler words between the secret word and its value ("my otp for the payment is 4521").
FILLER = r"(?:\s*(?:is|hai|है|=|:|-|number|no\.?|code|mera|meri|my|the|to|for|of|ka|ki)){0,4}\s*"
DIGITS = r"\d(?:[\s-]?\d){2,7}"

SECRET_PATTERNS = [
    re.compile(rf"{SECRET_WORDS}{FILLER}{DIGITS}", re.I),
    re.compile(rf"(?<![A-Za-z\d]){DIGITS}{FILLER}(?:my\s+|mera\s+)?{SECRET_WORDS}", re.I),
    re.compile(rf"{SECRET_WORDS}{FILLER}(?:{NUMBER_WORD}[\s,-]+){{2,}}{NUMBER_WORD}", re.I),
    re.compile(r"(?:password|passcode|पासवर्ड)\s*(?:is\s|=|:|hai\s|है\s)\s*\S+", re.I),
    re.compile(r"(?:password|passcode|पासवर्ड)\s+\S*(?=\S*\d)(?=\S*[^\w\s])\S+", re.I),
    re.compile(r"\b(?:\d[ -]?){13,19}\b"),  # card numbers
]

REDACTED = "[sensitive information removed]"

# Text from the LLM that must never reach the user.
NEGATION = re.compile(r"never|don't|do not|not share|mat |na kare|na karein|न करें|न करे|मत |कभी", re.I)
ASKS_SECRET = re.compile(
    rf"(?:share|send|tell|enter|provide|give|batao|bataiye|bataye|bhejiye|बताएं|बताइए|भेजें|साझा).{{0,40}}{SECRET_WORDS}|"
    rf"{SECRET_WORDS}.{{0,40}}(?:share kar|batao|bataiye|bataye|bhej|बताएं|बताइए|भेजें|साझा)", re.I)
FALSE_CLAIMS = re.compile(
    r"\bTX\s?\d{3,}|\bCMP\s?\d{3,}|i have (?:blocked|refunded|registered|reversed|raised)|"
    r"(?:we|i) (?:guarantee|promise)|guaranteed refund|definitely (?:get|receive)", re.I)


def contains_secret(text: str) -> bool:
    return any(p.search(text) for p in SECRET_PATTERNS)


def mask_numbers(text: str) -> str:
    """Mask long digit runs (phone, account, Aadhaar) before anything is stored or sent."""
    return re.sub(r"(?<![A-Za-z\d])\d(?:[ -]?\d){8,}", "[number removed]", text)


def is_unsafe_reply(reply: str) -> bool:
    if FALSE_CLAIMS.search(reply):
        return True
    for sentence in re.split(r"[.!?।\n]+", reply):
        if ASKS_SECRET.search(sentence) and not NEGATION.search(sentence):
            return True
    return False
