"""Tests for rule-based claim generation. No API key required.

Verifies that generated records keep their own branch's code (the per-code fix)
and that they adjudicate to a mix of PAY/DENY under their rule.
"""
from claimgen import sample_claims
from interpreter import evaluate
from schemas import Criterion, EligibilityBranch, Rule


def coding_rule() -> Rule:
    return Rule(
        rule_id="units",
        content_type="coding_policy",
        applicable_codes=["20610", "99213"],
        code_field="cpt",
        decision_labels={"PAY": "Allowed", "DENY": "Edit applies", "REVIEW": "Review"},
        branches=[
            EligibilityBranch(
                label="CPT 20610",
                selector=[Criterion(description="20610", field="cpt", op="==", value="20610")],
                requirements=[Criterion(description="<= 2 units", field="units", op="<=", value=2)],
            ),
            EligibilityBranch(
                label="CPT 99213",
                selector=[Criterion(description="99213", field="cpt", op="==", value="99213")],
                requirements=[Criterion(description="<= 1 unit", field="units", op="<=", value=1)],
            ),
        ],
    )


def test_each_branch_keeps_its_own_code():
    codes = {c.attributes.get("cpt") for c in sample_claims(coding_rule())}
    assert "20610" in codes and "99213" in codes


def test_generated_claims_adjudicate_mixed():
    rule = coding_rule()
    claims = sample_claims(rule)
    decisions = [evaluate(rule, c).decision for c in claims]
    assert "PAY" in decisions and "DENY" in decisions


def test_pass_record_for_each_branch_pays():
    rule = coding_rule()
    for c in sample_claims(rule):
        if "meets all" in (c.note or ""):
            assert evaluate(rule, c).decision == "PAY"
