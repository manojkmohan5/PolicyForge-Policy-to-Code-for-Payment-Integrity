"""Generate sample claims from a rule.

Uploaded (and example) policies have no ready-made claims, so we synthesize an
illustrative set straight from the rule: for each branch, one record that meets
every requirement (PAY) and one that just fails each requirement (DENY), plus one
record that trips each general exclusion. Failing records sit one step past the
threshold, so any later change to a threshold produces a visible flip.
"""
from __future__ import annotations

from typing import Any, List

from schemas import Claim, Criterion, Rule


def _is_number(value: Any) -> bool:
    try:
        float(value)
        return True
    except (TypeError, ValueError):
        return False


def _n(value: Any) -> int:
    return int(float(value))


def _satisfy(crit: Criterion) -> Any:
    """A value that makes a requirement TRUE."""
    op = crit.op
    if op in (">=", "<=", "=="):
        return _n(crit.value) if op != "==" and _is_number(crit.value) else crit.value
    if op == ">":
        return _n(crit.value) + 1
    if op == "<":
        return _n(crit.value) - 1
    if op == "in" and isinstance(crit.value, (list, tuple)) and crit.value:
        return crit.value[0]
    if op in ("!=", "not_in"):
        return "__ok__"
    return crit.value


def _violate(crit: Criterion) -> Any:
    """A value that makes a requirement FALSE (one step past the threshold)."""
    op = crit.op
    if op == ">=":
        return _n(crit.value) - 1 if _is_number(crit.value) else crit.value
    if op == ">":
        return _n(crit.value)
    if op == "<=":
        return _n(crit.value) + 1 if _is_number(crit.value) else crit.value
    if op == "<":
        return _n(crit.value)
    if op == "==":
        return "__violation__"
    if op == "!=":
        return crit.value
    if op == "in":
        return "__violation__"
    if op == "not_in":
        return crit.value[0] if isinstance(crit.value, (list, tuple)) and crit.value else crit.value
    return crit.value


def _nontrigger(crit: Criterion) -> Any:
    """A value that makes an exclusion FALSE (so a passing record isn't excluded)."""
    op = crit.op
    if op == ">":
        return _n(crit.value) if _is_number(crit.value) else crit.value
    if op == ">=":
        return _n(crit.value) - 1 if _is_number(crit.value) else crit.value
    if op == "<":
        return _n(crit.value)
    if op == "<=":
        return _n(crit.value) + 1 if _is_number(crit.value) else crit.value
    if op == "==":
        return "__ok__"
    if op == "!=":
        return crit.value
    if op == "in":
        return "__ok__"
    if op == "not_in":
        return crit.value[0] if isinstance(crit.value, (list, tuple)) and crit.value else crit.value
    return crit.value


def _trigger(crit: Criterion) -> Any:
    """A value that makes an exclusion TRUE (i.e. the record is excluded)."""
    return _violate(  # trip the exclusion = fail its negation
        Criterion(description="", field=crit.field, op=crit.op, value=crit.value, citation="")
    ) if crit.op in ("==", "!=", "in", "not_in") else {
        ">": _n(crit.value) + 1,
        ">=": _n(crit.value),
        "<": _n(crit.value) - 1,
        "<=": _n(crit.value),
    }[crit.op]


def _base_attributes(rule: Rule, branch_fields: set[str]) -> dict[str, Any]:
    attrs: dict[str, Any] = {}
    for f in rule.claim_fields:
        attrs[f.name] = 999 if f.type == "number" else "any"
    for name in branch_fields:
        attrs.setdefault(name, 999)
    return attrs


def sample_claims(rule: Rule) -> List[Claim]:
    code = rule.applicable_codes[0] if rule.applicable_codes else None
    claims: List[Claim] = []
    first_base: dict[str, Any] | None = None
    i = 1

    for branch in rule.branches:
        fields = {c.field for c in branch.selector + branch.requirements}
        fields |= {c.field for c in rule.general_exclusions}
        attrs = _base_attributes(rule, fields)

        if code is not None:
            attrs[rule.code_field] = code
        for c in branch.selector:
            if c.op == "==":
                attrs[c.field] = c.value
            elif c.op == "in" and isinstance(c.value, (list, tuple)) and c.value:
                attrs[c.field] = c.value[0]
        for c in branch.requirements:
            attrs[c.field] = _satisfy(c)
        for c in rule.general_exclusions:  # keep the passing record out of exclusions
            attrs[c.field] = _nontrigger(c)

        if first_base is None:
            first_base = dict(attrs)

        claims.append(Claim(claim_id=f"AUTO-{i:03d}", attributes=dict(attrs),
                            note=f"{branch.label}: meets all requirements"))
        i += 1

        for c in branch.requirements:
            bad = dict(attrs)
            bad[c.field] = _violate(c)
            claims.append(Claim(claim_id=f"AUTO-{i:03d}", attributes=bad,
                                note=f"{branch.label}: fails — {c.description}"))
            i += 1

    # One record that trips each general exclusion.
    if first_base is not None:
        for c in rule.general_exclusions:
            bad = dict(first_base)
            bad[c.field] = _trigger(c)
            claims.append(Claim(claim_id=f"AUTO-{i:03d}", attributes=bad,
                                note=f"fails — {c.description}"))
            i += 1

    if not claims:
        claims.append(Claim(claim_id="AUTO-001", attributes=_base_attributes(rule, set()),
                            note="sample record"))
    return claims
