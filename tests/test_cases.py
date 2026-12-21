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
        assert rows[0].evidence == "Refunds are processed within 7 business days."
        assert "expected 7, found 14" in rows[0].reason
        assert rows[1].score == 1.0
    if path.stem == "03_partial":
        assert rows[1].evidence == "Returned items must include their original packaging."
        assert "warranty" in rows[1].reason and "certificate" in rows[1].reason


@pytest.mark.xfail(strict=True, reason="Overlap misses the damaged-item condition")
def test_free_returns():
    policy = (CASES / "policy.txt").read_text(encoding="utf-8")
    row, = check(policy, "Returns are free.")
    assert row.verdict != "SUPPORTED"
