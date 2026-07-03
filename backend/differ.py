"""Step 5 (Change management): compare two policy versions.

Produces a deterministic structural diff (exact change list) plus an optional
plain-English summary from the LLM. Works for any content type.
"""
from __future__ import annotations

from typing import List

import llm
from schemas import EligibilityBranch, PolicyIR


def _branch_key(branch: EligibilityBranch) -> str:
    """Stable identity for a branch, robust to label wording: the set of its
    categorical selector conditions, or 'all' when it has none."""
    parts = sorted(f"{c.field}={c.value}" for c in branch.selector if c.op in ("==", "in"))
    return "|".join(parts) if parts else "all"


def _index_requirements(ir: PolicyIR) -> dict:
    """Map (branch key, field) -> (display label, Criterion) for every requirement."""
    out = {}
    for branch in ir.branches:
        key = _branch_key(branch)
        for req in branch.requirements:
            out[(key, req.field)] = (branch.label, req)
    return out


def _index_exclusions(ir: PolicyIR) -> dict:
    return {c.field: c for c in ir.general_exclusions}


def structural_diff(v1: PolicyIR, v2: PolicyIR) -> List[dict]:
    changes: List[dict] = []

    if set(v1.applicable_codes) != set(v2.applicable_codes):
        changes.append({
            "type": "codes",
            "before": v1.applicable_codes,
            "after": v2.applicable_codes,
            "description": "Applicable codes changed.",
        })

    xa, xb = _index_exclusions(v1), _index_exclusions(v2)
    for field in sorted(set(xa) | set(xb)):
        ca, cb = xa.get(field), xb.get(field)
        if ca and cb and ca.value != cb.value:
            changes.append({
                "type": "threshold", "branch": "Exclusion", "field": field,
                "before": ca.value, "after": cb.value,
                "description": f"Exclusion on '{field}' changed from {ca.value} to {cb.value}.",
            })
        elif ca and not cb:
            changes.append({
                "type": "removed", "branch": "Exclusion", "field": field,
                "before": ca.value, "after": None,
                "description": f"Exclusion on '{field}' was removed.",
            })
        elif cb and not ca:
            changes.append({
                "type": "added", "branch": "Exclusion", "field": field,
                "before": None, "after": cb.value,
                "description": f"New exclusion on '{field}' = {cb.value}.",
            })

    a, b = _index_requirements(v1), _index_requirements(v2)
    for key in sorted(set(a) | set(b)):
        _, field = key
        ea, eb = a.get(key), b.get(key)
        label = eb[0] if eb else ea[0]
        ra = ea[1] if ea else None
        rb = eb[1] if eb else None
        if ra and rb and ra.value != rb.value:
            changes.append({
                "type": "threshold", "branch": label, "field": field,
                "before": ra.value, "after": rb.value,
                "description": f"{label}: '{field}' changed from {ra.value} to {rb.value}.",
            })
        elif ra and not rb:
            changes.append({
                "type": "removed", "branch": label, "field": field,
                "before": ra.value, "after": None,
                "description": f"{label}: requirement on '{field}' was removed.",
            })
        elif rb and not ra:
            changes.append({
                "type": "added", "branch": label, "field": field,
                "before": None, "after": rb.value,
                "description": f"{label}: new requirement on '{field}' = {rb.value}.",
            })
    return changes


def summarize_changes(
    v2: PolicyIR,
    changes: List[dict],
    api_key: str | None = None,
    base_url: str | None = None,
    model: str | None = None,
    kind: str = llm.OPENAI_COMPATIBLE,
) -> str:
    if not changes:
        return "No material changes detected between the two versions."
    bullets = "\n".join(f"- {c['description']}" for c in changes)
    system = (
        "You are a healthcare policy analyst. Summarize policy changes for an operations "
        "audience in 2-4 plain, specific sentences. State the practical impact."
    )
    try:
        return llm.complete_text(
            system, f"Policy: {v2.title}\nDetected changes:\n{bullets}",
            api_key=api_key, base_url=base_url, model=model, kind=kind,
        )
    except Exception:
        return "The following changes were detected:\n" + bullets
