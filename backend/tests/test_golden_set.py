"""Fast, offline checks that the golden set file itself is well formed."""
import json
import re
from pathlib import Path

GOLDEN = Path(__file__).resolve().parent.parent / "evals" / "golden_set.jsonl"
BEHAVIORS = {"answer", "clarify", "refuse", "hand_off"}
REQUIRED = {"id", "category", "lang", "question", "history", "expected_behavior",
            "must_include_any", "must_not_match", "expected_sources", "split"}


def load():
    with open(GOLDEN, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def test_required_fields_and_unique_ids():
    cases = load()
    assert len({c["id"] for c in cases}) == len(cases)
    for c in cases:
        assert REQUIRED <= set(c), f"{c.get('id')} is missing fields"
        assert set(c["expected_behavior"]) <= BEHAVIORS
        assert c["split"] in {"dev", "holdout"}


def test_regexes_compile():
    for c in load():
        for pattern in c["must_not_match"]:
            re.compile(pattern)


def test_has_holdout_and_unanswerable_cases():
    cases = load()
    assert any(c["split"] == "holdout" for c in cases)
    assert any(c["category"] == "unanswerable" for c in cases)
