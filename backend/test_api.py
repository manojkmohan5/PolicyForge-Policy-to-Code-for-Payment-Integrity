"""API-level tests that do NOT require a Groq key. They cover app wiring, the
deterministic /api/run path, and rule-based claim generation.

Run from backend/:  python -m pytest -v
"""
from fastapi.testclient import TestClient

import main
from schemas import Criterion, EligibilityBranch, Rule

client = TestClient(main.app)


def _rule() -> Rule:
    return Rule(
        rule_id="colonoscopy-screening",
        content_type="coverage_policy",
        applicable_codes=["45378", "G0121"],
        code_field="cpt",
        branches=[
            EligibilityBranch(
                label="Average risk",
                selector=[Criterion(description="average", field="risk_status", op="==", value="average")],
                requirements=[
                    Criterion(description="age >= 50", field="member_age", op=">=", value=50),
                    Criterion(description="120 months", field="months_since_last_screening", op=">=", value=120),
                ],
            ),
            EligibilityBranch(
                label="High risk",
                selector=[Criterion(description="high", field="risk_status", op="==", value="high")],
                requirements=[Criterion(description="24 months", field="months_since_last_screening", op=">=", value=24)],
            ),
        ],
    )


def test_health_ok():
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert "classic_ocr" in body


def test_examples_present():
    r = client.get("/api/examples")
    assert r.status_code == 200
    examples = r.json()["examples"]
    assert len(examples) >= 4
    assert all("content_type" in e for e in examples)


def test_run_is_deterministic():
    rule = _rule().model_dump()
    claims = [
        {"claim_id": "A", "attributes": {"cpt": "45378", "member_age": 55, "risk_status": "average", "months_since_last_screening": 130}},
        {"claim_id": "B", "attributes": {"cpt": "45378", "member_age": 45, "risk_status": "average", "months_since_last_screening": 999}},
        {"claim_id": "C", "attributes": {"cpt": "45378", "member_age": 60, "risk_status": "high", "months_since_last_screening": 30}},
    ]
    r = client.post("/api/run", json={"rule": rule, "claims": claims})
    assert r.status_code == 200
    decisions = {v["claim_id"]: v["decision"] for v in r.json()["verdicts"]}
    assert decisions == {"A": "PAY", "B": "DENY", "C": "PAY"}


def test_sample_claims_generates_cases():
    r = client.post("/api/sample-claims", json={"rule": _rule().model_dump()})
    assert r.status_code == 200
    claims = r.json()["claims"]
    assert len(claims) >= 2
    assert all("attributes" in c for c in claims)
