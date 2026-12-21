import json
from pathlib import Path

import pytest

from checker import check

CASES = Path(__file__).resolve().parents[1] / "cases"


@pytest.mark.parametrize("path", sorted(CASES.glob("*.json")), ids=lambda p: p.stem)
def test_case(path):
    case = json.loads(path.read_text(encoding="utf-8"))
    policy = (path.parent / case["reference_file"]).read_text(encoding="utf-8")
    rows = check(policy, case["answer"])
    assert [r.verdict for r in rows] == case["expected_verdicts"]
    if path.stem == "04_contradicted":
        assert rows[0].evidence == "Customers must report damaged items within 48 hours of delivery."
        assert "expected 48, found 72" in rows[0].reason
        assert rows[1].score == 1.0
    if path.stem == "03_partial":
        assert rows[1].evidence == "Customers must request a return through their online account."
        assert "upload" in rows[1].reason and "photo" in rows[1].reason


def test_invented_benefit():
    policy = (CASES / "policy.txt").read_text(encoding="utf-8")
    row, = check(policy, "Customers receive loyalty points for every return.")
    assert row.verdict == "UNSUPPORTED"


def test_refund_deadline():
    policy = (CASES / "policy.txt").read_text(encoding="utf-8")
    row, = check(policy, "Refunds are processed within 14 business days.")
    assert row.verdict == "CONTRADICTED"
    assert row.evidence == "Refunds are processed within 7 business days."
    assert "expected 7, found 14" in row.reason


@pytest.mark.xfail(strict=True, reason="Overlap misses the damaged-item condition")
def test_free_returns():
    policy = (CASES / "policy.txt").read_text(encoding="utf-8")
    row, = check(policy, "Returns are free.")
    assert row.verdict != "SUPPORTED"
