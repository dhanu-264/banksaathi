"""Reusable banking tools. All data here is fictional DEMO data."""
import re

from safety import contains_secret, mask_numbers

DEMO_TRANSACTIONS = {
    "TX1001": {"status": "SUCCESS", "amount": 500, "payee": "Demo Grocery Store", "date": "2026-12-20"},
    "TX1002": {"status": "PENDING", "amount": 1200, "payee": "Demo Friend", "date": "2026-12-24"},
    "TX1003": {"status": "FAILED", "amount": 750, "payee": "Demo Electricity Board", "date": "2026-12-23"},
    "TX1004": {"status": "SUCCESS", "amount": 2000, "payee": "Demo Landlord", "date": "2026-12-18"},
}

_DIGIT_WORDS = {
    "zero": "0", "oh": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6",
    "seven": "7", "eight": "8", "nine": "9", "शून्य": "0", "ज़ीरो": "0", "जीरो": "0", "एक": "1", "वन": "1",
    "दो": "2", "टू": "2", "तीन": "3", "चार": "4", "पांच": "5", "पाँच": "5", "छह": "6", "सात": "7",
    "आठ": "8", "नौ": "9",
}
_TOKEN = "|".join(sorted(map(re.escape, _DIGIT_WORDS), key=len, reverse=True))
_TX_PREFIX = r"(?:\bt\.?\s*x\.?|टी\s*एक्स)"
_TX_PATTERN = re.compile(rf"{_TX_PREFIX}(?:\s*id)?[\s\-:]*((?:(?:\d|{_TOKEN})[\s\-,.]*){{3,8}})", re.I)


def _to_digits(chunk: str) -> str:
    return "".join(_DIGIT_WORDS.get(t.lower(), t) for t in re.findall(rf"\d|{_TOKEN}", chunk, re.I))


def extract_transaction_id(text: str, expecting_id: bool = False) -> str | None:
    """Find IDs in typed or spoken form: 'TX1002', 'T X one zero zero two', 'टी एक्स १००२'."""
    text = text.translate(str.maketrans("०१२३४५६७८९", "0123456789"))
    match = _TX_PATTERN.search(text)
    if match:
        digits = _to_digits(match.group(1))
        if len(digits) >= 3:
            return f"TX{digits}"
    if expecting_id:  # the user was asked for an ID and replied with just the number
        bare = re.fullmatch(r"\s*(\d{4})[\s.।]*", text)
        if bare:
            return f"TX{bare.group(1)}"
    return None


def check_transaction(transaction_id: str) -> dict:
    tx_id = re.sub(r"[\s-]", "", transaction_id or "").upper()
    record = DEMO_TRANSACTIONS.get(tx_id)
    if not record:
        return {"found": False, "transaction_id": tx_id, "demo_data": True}
    return {"found": True, "transaction_id": tx_id, "demo_data": True, **record}


def register_complaint(db, session_id: str, name: str, description: str,
                       transaction_id: str | None = None) -> str:
    """Validate and store a complaint. Returns the reference, e.g. CMP1001."""
    name, description = (name or "").strip(), (description or "").strip()
    if not name:
        raise ValueError("Name is required.")
    if len(description) < 5:
        raise ValueError("Please describe the issue in a few words.")
    if contains_secret(name) or contains_secret(description) or contains_secret(transaction_id or ""):
        raise ValueError("Remove OTP, PIN, password, CVV or card numbers before submitting.")
    tx_id = None
    if transaction_id and transaction_id.strip():
        record = check_transaction(transaction_id)
        if not record["found"]:
            raise ValueError("That transaction ID is not in the demo records.")
        tx_id = record["transaction_id"]
        existing = db.find_open(session_id, tx_id)
        if existing:
            raise ValueError(f"A complaint for {tx_id} is already open: {existing['reference']}.")
    return db.add(session_id, mask_numbers(name)[:60], tx_id, mask_numbers(description)[:500])
