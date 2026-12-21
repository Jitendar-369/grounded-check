import re
from dataclasses import dataclass

# A single extra word ("free") can change even a long claim.
SUPPORTED_THRESHOLD = 1.0
PARTIAL_THRESHOLD = 0.5  # At least half of the content has evidence.
CONTRADICTION_THRESHOLD = 0.6  # Avoid comparing unrelated policies.

NEGATIONS = {"not", "no", "never", "cannot", "non"}
STOP = set("a an the is are was were be to of for by in on and their can may get receive".split())


@dataclass
class ClaimResult:
    claim: str
    verdict: str
    score: float
    evidence: str
    reason: str


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|[;\n]+", text)
    return [part.strip() for part in parts if part.strip()]


def words(text: str) -> list[str]:
    return re.findall(r"[a-z]+", text.lower())


def normalize(text: str) -> set[str]:
    # Treat "go back" as a unit, without dropping "back" everywhere.
    text = re.sub(r"\bgo back\b", "issued", text.lower())
    tokens = set(words(text)) - STOP - NEGATIONS
    return {w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss")
            else w for w in tokens}


def has_negation(text: str) -> bool:
    return bool(NEGATIONS.intersection(words(text)))


def extract_numbers(text: str) -> set[tuple[str, str]]:
    pattern = r"(\$)?\s*(\d+(?:\.\d+)?)\b(?:\s+(business day|day|hour|week|month|dollar)s?\b)?"
    quantities = set()
    for currency, value, unit in re.findall(pattern, text.lower()):
        if "." in value:
            value = value.rstrip("0").rstrip(".")
        quantities.add((value, "dollar" if currency else unit or "number"))
    return quantities


def overlap(claim: set[str], evidence: set[str]) -> float:
    return len(claim & evidence) / len(claim) if claim else 0.0


def best_match(claim: str, sentences: list[str]) -> tuple[str, float]:
    tokens = normalize(claim)
    quantities = extract_numbers(claim)
    best, rank = "", (0.0, 0)
    for sentence in sentences:
        score = overlap(tokens, normalize(sentence))
        candidate = (score, len(quantities & extract_numbers(sentence)))
        if score and candidate > rank:
            best, rank = sentence, candidate
    return best, rank[0]


def evaluate_claim(claim: str, evidence: str, score: float) -> ClaimResult:
    def result(verdict, reason):
        return ClaimResult(claim, verdict, score, evidence, reason)

    known = extract_numbers(evidence)
    extra = sorted(extract_numbers(claim) - known)
    if score >= CONTRADICTION_THRESHOLD:
        for value, unit in extra:
            for expected, kind in sorted(known):
                if unit == kind:
                    return result("CONTRADICTED", f"{unit}: expected {expected}, found {value}")
        if has_negation(claim) != has_negation(evidence):
            return result("CONTRADICTED", "Negation differs from evidence")

    missing = sorted(normalize(claim) - normalize(evidence))
    missing.extend(f"{value} {unit}" for value, unit in extra)
    if not missing and score == SUPPORTED_THRESHOLD:
        return result("SUPPORTED", "All content words and quantities match")
    reason = "Not in evidence: " + ", ".join(missing) if missing else "No content words"
    if extra or score < PARTIAL_THRESHOLD:
        return result("UNSUPPORTED", reason)
    return result("PARTIAL", reason)


def check(reference: str, answer: str) -> list[ClaimResult]:
    sentences = split_sentences(reference)
    return [evaluate_claim(claim, *best_match(claim, sentences))
            for claim in split_sentences(answer)]
