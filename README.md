# Grounded or not

Check an AI answer against a policy, one sentence at a time. Python 3.10+
is enough to run the checker offline. No model, external services or installation needed.

## Try it

From the project root, run `python -m checker --case cases/03_partial.json`.

```text
Verdict       Score  Claim
------------------------------------------------------------------------
SUPPORTED     1.00   Refunds are processed within 7 business days.
  Evidence: Refunds are processed within 7 business days.
  Reason:   All content words and quantities match
PARTIAL       0.75   Returned items must include their original packaging and warranty certificate.
  Evidence: Returned items must include their original packaging.
  Reason:   Not in evidence: certificate, warranty
UNSUPPORTED   0.40   Customers receive loyalty points for every return.
  Evidence: Customers may return unused items within 30 days of delivery.
  Reason:   Not in evidence: every, loyalty, point
```

Add `--json` for an array of results. For your own UTF-8 files, pass
`--reference ref.txt --answer answer.txt` instead of `--case`.
The API is `from checker import check`, then `check(reference, answer)`.

## Tests

Run **`python -m pytest`** with pytest installed. For a fresh Python environment
with pip access, run this in PowerShell or a POSIX shell.

```text
python -m pip install -r requirements-dev.txt; python -m pytest
```

Only installation may need network access. One strict xfail records the free returns bug below.

## How it works

- Split at sentence boundaries, newlines and semicolons. Keep clauses joined by "and" together.
- Lowercase English words, remove common fillers and simplify plurals. "Returned" stays distinct from "return".
- Score each sentence by the fraction of unique claim words it covers. Break ties by matching quantities, then document order. Scores measure coverage, not probability.
- Keep negation out of the score. For example, "non-refundable" contributes "refundable" and a separate negative flag.
- At 60% coverage or higher, conflicting values for the same unit or opposite negation flags yield CONTRADICTED. A quantity absent from the evidence otherwise gives UNSUPPORTED. No unit conversion is attempted.
- Require 100% coverage for SUPPORTED because one added detail can change the meaning. At least 50% earns PARTIAL, otherwise UNSUPPORTED. Reasons list normalized words missing from the selected sentence.

## Where it gets it wrong

These results came from running the shared policy in cases/policy.txt.

| Answer | Actual verdict | Why it fails |
| --- | --- | --- |
| Returns are free. | SUPPORTED (1.00) | "Damaged items qualify for free return shipping." contains both words. The checker misses the condition, even though customers normally pay. |
| Buyers can send back unworn products within 30 days. | UNSUPPORTED (0.29) | Only "within" and "day" overlap. The checker misses the paraphrase. |
| Customers pay return shipping unless their item is damaged. | PARTIAL (0.57) | The general rule and exception appear in different sentences. Only the exception is selected. |
| Refunds go back to the original payment method. | PARTIAL (0.67) | "go back" means "issued" but shares no words with it. |
| Customers receive loyalty points for every return. (with "every" as a stopword) | PARTIAL (0.50) | Removing one filler word moved the score from 0.40 to 0.50 and changed the verdict. Short claims make the thresholds fragile. |

## Where I stopped / what I'd change

The CLI, five cases and tests are complete. I skipped missing-fact detection.
With more time I'd detect when a claim drops a condition from its evidence, as when "Returns are free" matches "Damaged items qualify for free return shipping".
