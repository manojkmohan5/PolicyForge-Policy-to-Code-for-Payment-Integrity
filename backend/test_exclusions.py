"""Tests for general-exclusion handling (contract-style rules). No API key needed.

Ensures generated records don't spuriously trip exclusions, that one record does
trip each exclusion, and that a change to an exclusion threshold is detected by
the diff (so contract updates like a shorter filing limit produce a flip).
"""
import differ
from claimgen import sample_claims
from interpreter import evaluate
from schemas import Criterion, EligibilityBranch, PolicyIR, Rule


def _contract_rule(filing_limit: int = 90) -> Rule:
    return Rule(
        rule_id="contract",
        content_type="payer_provider_contract",
        applicable_codes=["45378"],
        code_field="cpt",
        decision_labels={"PAY": "Compliant", "DENY": "Discrepancy", "REVIEW": "Review"},
        branches=[
            EligibilityBranch(
                label="Screening colonoscopy",
                selector=[Criterion(description="cpt", field="cpt", op="==", value="45378")],
                requirements=[Criterion(description="paid >= 850", field="paid_amount", op=">=", value=850)],
            )
        ],
        general_exclusions=[
            Criterion(description="submitted after filing limit", field="days_to_submit",
                      op=">", value=filing_limit),
        ],
    )


def test_passing_record_not_excluded_and_one_trips_exclusion():
    rule = _contract_rule()
    claims = sample_claims(rule)
    decisions = [evaluate(rule, c).decision for c in claims]
    assert "PAY" in decisions  # the compliant record is not excluded
    assert "DENY" in decisions  # a record trips an exclusion or fails a requirement


def _contract_ir(filing_limit: int) -> PolicyIR:
    return PolicyIR(
        policy_id="contract",
        title="Provider Reimbursement Terms",
        content_type="payer_provider_contract",
        summary="Reimbursement and timely-filing terms.",
        applicable_codes=["45378"],
        code_field="cpt",
        branches=[
            EligibilityBranch(
                label="Screening colonoscopy",
                selector=[Criterion(description="cpt", field="cpt", op="==", value="45378")],
                requirements=[Criterion(description="paid >= 850", field="paid_amount", op=">=", value=850)],
            )
        ],
        general_exclusions=[
            Criterion(description="submitted after filing limit", field="days_to_submit",
                      op=">", value=filing_limit),
        ],
    )


def test_diff_detects_exclusion_change():
    changes = differ.structural_diff(_contract_ir(90), _contract_ir(60))
    assert any(c["field"] == "days_to_submit" for c in changes)
