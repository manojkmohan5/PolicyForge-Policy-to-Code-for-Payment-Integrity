"""Step 3 (Codify): turn a PolicyIR into an executable Rule.

The executable Rule is built deterministically from the IR (so adjudication never
depends on free-form code generation). The LLM additionally produces a readable
Python rendering for display; a deterministic template is used if that call fails.
"""
from __future__ import annotations

import llm
from schemas import PolicyIR, Rule

_OP_PY = {"not_in": "not in", "in": "in"}

_PY_SYSTEM = """You translate a structured healthcare rule into ONE readable, self-contained
Python function for documentation. Signature:
    def adjudicate(claim: dict) -> dict
It returns {"decision": <"PAY"|"DENY"|"REVIEW">, "reason": <str>}.
`claim` is a dict whose keys are the rule's fields. Output ONLY Python code. No prose, no fences."""


def to_executable_rule(ir: PolicyIR) -> Rule:
    """Deterministic IR -> executable Rule (no LLM, no display code)."""
    return Rule(
        rule_id=ir.policy_id or "policy-rule",
        content_type=ir.content_type,
        applicable_codes=ir.applicable_codes,
        code_field=ir.code_field,
        branches=ir.branches,
        general_exclusions=ir.general_exclusions,
        claim_fields=ir.claim_fields,
        decision_labels=ir.decision_labels,
        default_decision="REVIEW",
        notes=ir.summary,
    )


def _fallback_python(rule: Rule) -> str:
    def expr(c):
        op = _OP_PY.get(c.op, c.op)
        return f"claim.get({c.field!r}) {op} {c.value!r}"

    lines = ["def adjudicate(claim: dict) -> dict:"]
    if rule.applicable_codes:
        lines += [
            f"    if claim.get({rule.code_field!r}) not in {rule.applicable_codes!r}:",
            "        return {'decision': 'REVIEW', 'reason': 'Outside policy scope'}",
        ]
    for b in rule.branches:
        sel = " and ".join(expr(c) for c in b.selector) or "True"
        lines.append(f"    if {sel}:  # {b.label}")
        if b.requirements:
            req = " and ".join(expr(c) for c in b.requirements)
            lines.append(f"        if {req}:")
            lines.append(f"            return {{'decision': 'PAY', 'reason': {b.label!r}}}")
            lines.append("        return {'decision': 'DENY', 'reason': 'Requirements not met'}")
        else:
            lines.append(f"        return {{'decision': 'PAY', 'reason': {b.label!r}}}")
    lines.append(f"    return {{'decision': {rule.default_decision!r}, 'reason': 'No category matched'}}")
    return "\n".join(lines)


def generate_rule(
    ir: PolicyIR,
    api_key: str | None = None,
    base_url: str | None = None,
    model: str | None = None,
    kind: str = llm.OPENAI_COMPATIBLE,
) -> Rule:
    rule = to_executable_rule(ir)
    try:
        code = llm.complete_text(
            _PY_SYSTEM, "Rule (JSON):\n" + ir.model_dump_json(indent=2),
            api_key=api_key, base_url=base_url, model=model, kind=kind,
        )
        code = code.replace("```python", "").replace("```", "").strip()
        if "def adjudicate" not in code:
            code = _fallback_python(rule)
    except Exception:
        code = _fallback_python(rule)
    rule.python_code = code
    return rule
