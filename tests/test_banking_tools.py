import pytest

from banking_tools import check_transaction, extract_transaction_id, register_complaint
from database import ComplaintDB


@pytest.fixture
def db(tmp_path):
    return ComplaintDB(str(tmp_path / "test.db"))


@pytest.mark.parametrize("tx,status", [("TX1001", "SUCCESS"), ("tx1002", "PENDING"),
                                       ("TX 1003", "FAILED"), ("TX-1004", "SUCCESS")])
def test_lookup_existing(tx, status):
    result = check_transaction(tx)
    assert result["found"] and result["status"] == status and result["demo_data"]


def test_lookup_unknown():
    assert check_transaction("TX9999")["found"] is False


@pytest.mark.parametrize("spoken", ["TX1002.", "my id is T X 1002", "tx one zero zero two",
                                    "टी एक्स १००२", "T.X. 1-0-0-2"])
def test_extract_spoken_ids(spoken):
    assert extract_transaction_id(spoken) == "TX1002"


def test_bare_number_only_when_asked():
    assert extract_transaction_id("1002") is None
    assert extract_transaction_id("1002", expecting_id=True) == "TX1002"


def test_register_and_persist(db):
    assert register_complaint(db, "s1", "Asha", "Money not received", "TX1002") == "CMP1001"
    assert register_complaint(db, "s1", "Asha", "Card machine issue") == "CMP1002"
    saved = ComplaintDB(db.path).list("s1")
    assert [c["reference"] for c in saved] == ["CMP1002", "CMP1001"]
    assert db.list("another-session") == []


@pytest.mark.parametrize("name,description,tx", [
    ("", "Money not received", None), ("Asha", "x", None),
    ("Asha", "my otp is 445566", None), ("Asha", "Money not received", "TX9999")])
def test_register_rejects_bad_input(db, name, description, tx):
    with pytest.raises(ValueError):
        register_complaint(db, "s1", name, description, tx)
    assert db.list("s1") == []


def test_duplicate_rejected_and_numbers_masked(db):
    register_complaint(db, "s1", "Asha", "Call me on 9876543210", "TX1002")
    assert "9876543210" not in db.list("s1")[0]["description"]
    with pytest.raises(ValueError, match="already open"):
        register_complaint(db, "s1", "Asha", "Again please", "TX1002")
