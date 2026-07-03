"""Unit tests for the deterministic interpreter. No API key required.

Run from the backend/ directory:  python -m pytest -v
"""
from interpreter import evaluate
from schemas import Claim, Criterion, EligibilityBranch, Rule


def make_rule(interval_months: int = 120, min_age: int = 50) -> Rule:
    """Screening-colonoscopy coverage rule (the demo policy)."""
    return Rule(
        rule_id="colonoscopy-screening",
        content_type="coverage_policy",
        applicable_codes=["45378", "G0121"],
        code_field="cpt",
        branches=[
            EligibilityBranch(
                label="Average risk",
                selector=[Criterion(description="average-risk member", field="risk_status",
                                    op="==", value="average")],
                requirements=[
                    Criterion(description=f"member age >= {min_age}", field="member_age",
                              op=">=", value=min_age, citation="age and older"),
                    Criterion(description=f"{interval_months} months since last screening",
                              field="months_since_last_screening", op=">=", value=interval_months,
                              citation="once every 120 months"),
                ],
            ),
            EligibilityBranch(
                label="High risk",
                selector=[Criterion(description="high-risk member", field="risk_status",
                                    op="==", value="high")],
                requirements=[Criterion(description="24 months since last screening",
                                        field="months_since_last_screening", op=">=", value=24,
                                        citation="high risk once every 24 months")],
            ),
        ],
    )


def claim(cid, age, risk, months, cpt="45378"):
    return Claim(claim_id=cid, attributes={
        "cpt": cpt, "member_age": age, "risk_status": risk,
        "months_since_last_screening": months,
    })


def test_pay_average_risk():
    assert evaluate(make_rule(), claim("c1", 55, "average", 130)).decision == "PAY"


def test_deny_interval_not_met():
    v = evaluate(make_rule(), claim("c2", 55, "average", 30))
    assert v.decision == "DENY"
    assert any("month" in f.lower() for f in v.failed_criteria)


def test_deny_under_age():
    v = evaluate(make_rule(), claim("c3", 45, "average", 999))
    assert v.decision == "DENY"
    assert any("age" in f.lower() for f in v.failed_criteria)


def test_pay_high_risk_shorter_interval():
    v = evaluate(make_rule(), claim("c4", 60, "high", 30))
    assert v.decision == "PAY"
    assert v.matched_branch == "High risk"


def test_out_of_scope_code_is_review():
    assert evaluate(make_rule(), claim("c5", 60, "average", 999, cpt="99213")).decision == "REVIEW"


def test_no_branch_match_is_review():
    assert evaluate(make_rule(), claim("c6", 60, "unknown", 999)).decision == "REVIEW"


def test_policy_change_flips_decision():
    """Lowering the start age 50 -> 45 flips a 47-year-old from DENY to PAY."""
    c = claim("c1", 47, "average", 200)
    assert evaluate(make_rule(min_age=50), c).decision == "DENY"
    assert evaluate(make_rule(min_age=45), c).decision == "PAY"
