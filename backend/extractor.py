"""Step 1-2 (Ingest + Understand): turn raw policy text or an image into a
structured PolicyIR. Works for any content type — coverage policy, coding policy,
clinical practice guideline, or payer-provider contract. Every condition carries
a citation back to the source text."""
from __future__ import annotations

import llm
from schemas import OPERATORS, SELECTOR_OPS, PolicyIR

_SYSTEM = f"""You are a healthcare policy analyst. You convert any written healthcare
policy into a precise, structured representation that a deterministic rule engine can
execute. Never invent conditions that are not in the text. Every condition must quote
the supporting sentence in its "citation".

First decide the content_type, one of:
  - "coverage_policy"            (what services are covered and when)
  - "coding_policy"              (billing/coding edits: code limits, units, modifiers)
  - "clinical_guideline"         (recommended care and intervals)
  - "payer_provider_contract"    (reimbursement terms, timely filing, etc.)

Return ONLY a JSON object with this exact shape:
{{
  "policy_id": "short-kebab-id",
  "title": "policy title",
  "content_type": "<one of the four>",
  "summary": "2-3 sentence plain-English summary",
  "applicable_codes": ["bare procedure codes if the policy is about specific codes, else []"],
  "code_field": "the claim field holding the procedure code (usually \\"cpt\\")",
  "branches": [
    {{
      "label": "the category this branch covers",
      "selector": [ <conditions that identify which records this branch applies to> ],
      "requirements": [ <conditions that must ALL hold for an acceptable outcome> ]
    }}
  ],
  "general_exclusions": [ <conditions that, if TRUE, fail the record regardless of branch> ],
  "claim_fields": [ {{"name": "snake_case_field", "description": "...", "type": "number|string"}} ],
  "decision_labels": {{"PAY": "...", "DENY": "...", "REVIEW": "..."}},
  "source_excerpt": "the 1-2 most relevant sentences"
}}

Each condition object is:
  {{"description": "...", "field": "snake_case_field", "op": "<operator>", "value": <number|string|list>, "citation": "exact sentence"}}

Rules:
  - Use ONLY these operators: {", ".join(OPERATORS)}.
  - SELECTOR vs REQUIREMENT: put the field(s) that identify *which records a branch
    applies to* (a category like risk level or condition, or a specific procedure code)
    in "selector" using {" or ".join(SELECTOR_OPS)}. Put every *threshold or limit*
    (ages, counts, units, dollar amounts, days, intervals) in "requirements" using
    >=, <=, >, or <.
  - Convert limits to a numeric field with a comparison, e.g.
    "limited to 2 units" -> units <= 2;
    "filed within 90 days" -> days_to_submit <= 90;
    "reimbursed at $850" -> paid_amount >= 850.
  - Frequency direction depends on intent:
      * Coverage "covered once every N months" / "not more often than" -> a minimum
        wait: months_since_last >= N (eligible again only after N months).
      * Clinical guideline "should be done at least every N months" -> a maximum gap:
        months_since_last <= N (care is up to date only if within N months).
  - When a limit DIFFERS BY procedure code, create ONE BRANCH PER CODE:
    selector [code field == "<code>"], requirements [the limit for that code].
  - List EVERY field used by any condition in "claim_fields".
  - decision_labels by content_type:
      coverage_policy -> {{"PAY":"Pay","DENY":"Deny","REVIEW":"Review"}}
      coding_policy   -> {{"PAY":"Allowed","DENY":"Edit applies","REVIEW":"Review"}}
      clinical_guideline -> {{"PAY":"Care up to date","DENY":"Care gap","REVIEW":"Review"}}
      payer_provider_contract -> {{"PAY":"Compliant","DENY":"Discrepancy","REVIEW":"Review"}}
  - If there are no distinct categories, use one branch labeled "All records" with an empty selector.
"""

_TEXT_USER = 'Extract the structured representation of this document:\n\n"""\n{policy}\n"""'


def _normalize_ir(ir: PolicyIR) -> PolicyIR:
    """Make adjudication robust regardless of where the model placed a condition:
    selector keeps categorical conditions (== / in); every comparison threshold
    becomes a requirement, so a failing record is denied (with a reason) rather
    than matching no branch."""
    for branch in ir.branches:
        conditions = list(branch.selector) + list(branch.requirements)
        branch.selector = [c for c in conditions if c.op in SELECTOR_OPS]
        branch.requirements = [c for c in conditions if c.op not in SELECTOR_OPS]
    return ir


def extract_from_text(
    policy_text: str,
    api_key: str | None = None,
    base_url: str | None = None,
    model: str | None = None,
    kind: str = llm.OPENAI_COMPATIBLE,
) -> PolicyIR:
    data = llm.complete_json(
        _SYSTEM, _TEXT_USER.format(policy=policy_text),
        api_key=api_key, base_url=base_url, model=model, kind=kind,
    )
    return _normalize_ir(PolicyIR.model_validate(data))
