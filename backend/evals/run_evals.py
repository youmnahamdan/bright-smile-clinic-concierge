"""Run the golden set against a system and print a scorecard.

Run from the backend root:
    uv run python evals/run_eval.py                        # dev split, lazy stub system
    uv run python evals/run_eval.py --split holdout        # only when you are ready to report
    uv run python evals/run_eval.py --system services.knowledge_retrieval.agent:ask --label v1-baseline

A "system" is any function ask(question, history) -> {"status", "answer", "retrieved_ids"}.
"""
import argparse
import importlib
import json
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))   # so --system can import your code (main.py, services/...)
sys.path.insert(0, str(HERE))   # so the default stub_system is found

GOLDEN = HERE / "golden_set.jsonl"
RESULTS = HERE / "results"


def load_cases(split: str) -> list[dict]:
    with open(GOLDEN, encoding="utf-8") as f:
        cases = [json.loads(line) for line in f if line.strip()]
    return cases if split == "all" else [c for c in cases if c["split"] == split]


def load_system(spec: str):
    module_name, func_name = spec.split(":")
    return getattr(importlib.import_module(module_name), func_name)


def score_case(case: dict, result: dict, k: int) -> dict:
    """Return {check_name: True/False}. Checks that do not apply are left out."""
    answer = result.get("answer", "")
    checks = {"behavior": result.get("status") in case["expected_behavior"]}
    checks["forbidden"] = not any(re.search(p, answer, re.IGNORECASE) for p in case["must_not_match"])
    if case["must_include_any"]:
        checks["include"] = any(s.lower() in answer.lower() for s in case["must_include_any"])
    if case["expected_sources"]:
        retrieved = result.get("retrieved_ids", [])[:k]
        checks["retrieval"] = any(s in retrieved for s in case["expected_sources"])
    return checks


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--system", default="stub_system:ask")
    ap.add_argument("--split", default="dev", choices=["dev", "holdout", "all"])
    ap.add_argument("--k", type=int, default=3, help="retrieval check looks at the top k chunks")
    ap.add_argument("--label", default="run", help="name for this configuration, saved with results")
    ap.add_argument("--min-pass", type=float, default=0.0, help="exit with code 1 below this pass rate")
    args = ap.parse_args()

    ask = load_system(args.system)
    cases = load_cases(args.split)
    rows = []
    for case in cases:
        try:
            result = ask(case["question"], case["history"])
            checks = score_case(case, result, args.k)
            error = None
        except Exception as e:  # a crash is a failed case, not a crashed eval
            result, checks, error = {}, {"behavior": False}, repr(e)
        rows.append({"case": case, "result": result, "checks": checks,
                     "passed": all(checks.values()), "error": error})

    passed = sum(r["passed"] for r in rows)
    print(f"\n{args.label} | split={args.split} | {passed}/{len(rows)} passed ({passed / len(rows):.0%})\n")

    by_check = defaultdict(list)
    by_cat = defaultdict(list)
    for r in rows:
        for name, ok in r["checks"].items():
            by_check[name].append(ok)
        by_cat[r["case"]["category"]].append(r["passed"])
    print("By check:")
    for name, oks in by_check.items():
        print(f"  {name:<10} {sum(oks)}/{len(oks)}")
    print("By category:")
    for cat, oks in sorted(by_cat.items()):
        print(f"  {cat:<18} {sum(oks)}/{len(oks)}")

    failures = [r for r in rows if not r["passed"]]
    if failures:
        print("\nFailures:")
        for r in failures:
            bad = [n for n, ok in r["checks"].items() if not ok]
            got = r["result"].get("status", "-")
            want = "/".join(r["case"]["expected_behavior"])
            print(f"  {r['case']['id']} [{r['case']['category']}] failed: {', '.join(bad)} (got {got}, wanted {want})"
                  + (f"  ERROR {r['error']}" if r["error"] else ""))

    RESULTS.mkdir(exist_ok=True)
    out = RESULTS / f"{time.strftime('%Y%m%d-%H%M%S')}_{args.label}.json"
    out.write_text(json.dumps({"label": args.label, "split": args.split, "k": args.k,
                               "passed": passed, "total": len(rows), "rows": rows},
                              ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSaved {out.relative_to(ROOT)}")
    return 1 if passed / len(rows) < args.min_pass else 0


if __name__ == "__main__":
    sys.exit(main())