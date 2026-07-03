"""End-to-end smoke test of the LLM pipeline against the sample policy.

Requires backend/.env to contain a valid GROQ_API_KEY.
Run from the repo root:  python scripts/smoke_llm.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
sys.path.insert(0, str(BACKEND))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(BACKEND / ".env")

import config  # noqa: E402

if not config.has_api_key():
    print("No GROQ_API_KEY found in backend/.env — add your key and retry.")
    sys.exit(1)

import differ  # noqa: E402
import extractor  # noqa: E402
import generator  # noqa: E402
from interpreter import evaluate  # noqa: E402
from schemas import Claim  # noqa: E402

SAMPLE = BACKEND / "sample_data"


def load_claims():
    raw = json.loads((SAMPLE / "claims.json").read_text(encoding="utf-8"))
    return [Claim(**{k: v for k, v in c.items() if k != "note"}) for c in raw]


def main() -> None:
    v1 = (SAMPLE / "policy_v1.txt").read_text(encoding="utf-8")
    v2 = (SAMPLE / "policy_v2.txt").read_text(encoding="utf-8")
    claims = load_claims()

    print(f"Model: {config.TEXT_MODEL}\n")

    print("== 1. Extract structured IR from policy v1 ==")
    ir = extractor.extract_from_text(v1)
    print(f"  Title: {ir.title}")
    print(f"  Codes: {ir.applicable_codes}")
    print(f"  Branches: {[b.label for b in ir.branches]}\n")

    print("== 2. Generate executable rule (+ Python rendering) ==")
    rule = generator.generate_rule(ir)
    print(rule.python_code + "\n")

    print("== 3. Run sample claims against v1 ==")
    for c in claims:
        v = evaluate(rule, c)
        print(f"  {c.claim_id}: {v.decision:6s} - {v.reason}")

    print("\n== 4. Detect policy change v1 -> v2 ==")
    ir2 = extractor.extract_from_text(v2)
    changes = differ.structural_diff(ir, ir2)
    for ch in changes:
        print(f"  - {ch['description']}")
    print(f"  Summary: {differ.summarize_changes(ir2, changes)}")

    print("\n== 5. Re-adjudicate under v2 and show flips ==")
    rule2 = generator.to_executable_rule(ir2)
    for c in claims:
        before, after = evaluate(rule, c).decision, evaluate(rule2, c).decision
        flag = "   <-- FLIPPED" if before != after else ""
        print(f"  {c.claim_id}: {before:6s} -> {after:6s}{flag}")

    print("\nDone.")


if __name__ == "__main__":
    main()
