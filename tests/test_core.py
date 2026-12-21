from checker import check
from checker.core import extract_numbers, normalize, split_sentences


def test_split():
    assert split_sentences("Pay $12.50; keep A and B. Done!") == [
        "Pay $12.50", "keep A and B.", "Done!"
    ]


def test_numbers():
    assert extract_numbers("$15, 30 days, 48 hours and 2 items") == {
        ("15", "dollar"), ("30", "day"), ("48", "hour"), ("2", "number")
    }


def test_negation():
    assert normalize("not no never cannot non-refundable") == {"refundable"}


def test_empty():
    assert check("Anything.", "") == []
    assert check("", "Shipping is free.")[0].verdict == "UNSUPPORTED"


def test_unrelated_negation():
    assert check("Gift cards are not refundable.", "Shipping is free.")[0].verdict == "UNSUPPORTED"


def test_long_claim():
    policy = "Customers must request a return through their online account before delivery."
    row, = check(policy, policy.replace("delivery", "express delivery"))
    assert row.score > 0.85
    assert row.verdict == "PARTIAL"
    assert "express" in row.reason


def test_new_amount():
    row, = check("Shipping costs apply.", "Shipping costs $15.")
    assert row.verdict == "UNSUPPORTED"
    assert "15" in row.reason
