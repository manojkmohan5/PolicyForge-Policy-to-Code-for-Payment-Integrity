"""Deterministic rule interpreter.

No LLM calls. Takes a structured Rule and a Claim (whose fields live in
`attributes`) and returns a Verdict. Works for any content type because it only
compares the fields the rule references against the fields the claim carries.
Internal outcomes are PAY / DENY / REVIEW; the UI relabels them per content type.
"""
from __future__ import annotations

import re
from typing import Any

from schemas import Claim, Criterion, EligibilityBranch, Rule, Verdict

# Matches a CPT (5 digits) or HCPCS (letter + 4 digits) inside a longer string,
# so "CPT 45378" and "HCPCS G0121" normalize to "45378" / "G0121".
_CODE_RE = re.compile(r"[A-Z]?\d{4,5}")


def _norm_code(value: Any) -> str:
    text = str(value or "").upper()
    match = _CODE_RE.search(text)
    return match.group(0) if match else text.strip()


def _coerce(value: Any) -> Any:
    return value.strip().lower() if isinstance(value, str) else value


def _compare(left: Any, op: str, right: Any) -> bool:
    if op in (">=", "<=", ">", "<"):
        try:
            left_n, right_n = float(left), float(right)
        except (TypeError, ValueError):
            return False
        return {
            ">=": left_n >= right_n,
            "<=": left_n <= right_n,
            ">": left_n > right_n,
            "<": left_n < right_n,
        }[op]

    left_c = _coerce(left)
    if op == "==":
        return left_c == _coerce(right)
    if op == "!=":
        return left_c != _coerce(right)
    if op in ("in", "not_in"):
        seq = right if isinstance(right, (list, tuple, set)) else [right]
        members = [_coerce(x) for x in seq]
        return (left_c in members) if op == "in" else (left_c not in members)
    return False


def _holds(crit: Criterion, fields: dict[str, Any]) -> bool:
    if crit.field not in fields:
        return False
    return _compare(fields[crit.field], crit.op, crit.value)


def evaluate(rule: Rule, claim: Claim) -> Verdict:
    fields = dict(claim.attributes)

    # 1. Scope: if the rule is code-based and the claim carries that code, check it.
    if rule.applicable_codes and rule.code_field in fields:
        codes = [_norm_code(c) for c in rule.applicable_codes]
        if _norm_code(fields[rule.code_field]) not in codes:
            return Verdict(
                claim_id=claim.claim_id,
                decision="REVIEW",
                reason=f"Code {fields[rule.code_field]} is outside the scope of this policy.",
            )

    # 2. Hard exclusions: any matching exclusion denies outright.
    for exc in rule.general_exclusions:
        if _holds(exc, fields):
            return Verdict(
                claim_id=claim.claim_id,
                decision="DENY",
                reason=f"Excluded: {exc.description}",
                failed_criteria=[exc.description],
                citations=[exc.citation] if exc.citation else [],
            )

    # 3. Select the branch that applies to this record.
    matched: EligibilityBranch | None = None
    for branch in rule.branches:
        if all(_holds(s, fields) for s in branch.selector):
            matched = branch
            break

    if matched is None:
        return Verdict(
            claim_id=claim.claim_id,
            decision=rule.default_decision,
            reason="No category matched this record; manual review required.",
        )

    # 4. All requirements must hold.
    failed = [r for r in matched.requirements if not _holds(r, fields)]
    if not failed:
        return Verdict(
            claim_id=claim.claim_id,
            decision="PAY",
            reason=f"Meets all {matched.label} requirements.",
            matched_branch=matched.label,
            citations=[r.citation for r in matched.requirements if r.citation],
        )

    return Verdict(
        claim_id=claim.claim_id,
        decision="DENY",
        reason="Does not meet: " + "; ".join(f.description for f in failed),
        matched_branch=matched.label,
        failed_criteria=[f.description for f in failed],
        citations=[f.citation for f in failed if f.citation],
    )
