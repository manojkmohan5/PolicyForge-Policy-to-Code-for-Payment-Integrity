"""Pydantic data models shared across the PolicyForge backend.

The engine is content-type agnostic. A policy of any kind — coverage policy,
coding policy, clinical practice guideline, or payer-provider contract — is
extracted into a PolicyIR whose conditions reference arbitrary claim fields.
Claims carry those fields in a generic `attributes` map, so the same
deterministic interpreter handles every content type.

    raw policy text/image  --(extractor, LLM)-->  PolicyIR
    PolicyIR               --(generator)------->  Rule  (+ display Python)
    Rule + Claim           --(interpreter)----->  Verdict   (deterministic, no LLM)
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

# Internal outcomes. Display text per content type comes from decision_labels.
DECISIONS = ("PAY", "DENY", "REVIEW")

OPERATORS = (">=", "<=", ">", "<", "==", "!=", "in", "not_in")

# Operators that designate a population/category (go in a branch selector).
SELECTOR_OPS = ("==", "in")

CONTENT_TYPES = (
    "coverage_policy",
    "coding_policy",
    "clinical_guideline",
    "payer_provider_contract",
)


def default_decision_labels() -> Dict[str, str]:
    return {"PAY": "Pay", "DENY": "Deny", "REVIEW": "Review"}


class Criterion(BaseModel):
    """A single testable condition, e.g. member_age >= 45 or paid_amount >= 850."""
    description: str = Field(..., description="Plain-English statement of the condition")
    field: str = Field(..., description="Claim field name this condition tests")
    op: str = Field(..., description="One of OPERATORS")
    value: Any = Field(..., description="Comparison value (number, string, or list)")
    citation: str = Field("", description="Exact policy sentence this condition came from")


class EligibilityBranch(BaseModel):
    """One category the policy distinguishes (e.g. average vs high risk, or a
    specific procedure code in a contract). The selector picks which records the
    branch applies to; requirements must all hold for an acceptable outcome."""
    label: str
    selector: List[Criterion] = Field(default_factory=list)
    requirements: List[Criterion] = Field(default_factory=list)


class ClaimField(BaseModel):
    """Describes a field a claim/record should carry, for display and test-data generation."""
    name: str
    description: str = ""
    type: str = "number"  # "number" | "string"


class PolicyIR(BaseModel):
    """Structured understanding of a written policy (any content type)."""
    policy_id: str
    title: str
    content_type: str = "coverage_policy"
    summary: str = Field(..., description="Plain-English summary of what the policy requires")
    applicable_codes: List[str] = Field(default_factory=list)
    code_field: str = "cpt"
    code_citation: str = ""
    branches: List[EligibilityBranch] = Field(default_factory=list)
    general_exclusions: List[Criterion] = Field(default_factory=list)
    claim_fields: List[ClaimField] = Field(default_factory=list)
    decision_labels: Dict[str, str] = Field(default_factory=default_decision_labels)
    source_excerpt: str = ""


class Rule(BaseModel):
    """Executable rule derived from a PolicyIR."""
    rule_id: str
    content_type: str = "coverage_policy"
    applicable_codes: List[str] = Field(default_factory=list)
    code_field: str = "cpt"
    branches: List[EligibilityBranch] = Field(default_factory=list)
    general_exclusions: List[Criterion] = Field(default_factory=list)
    claim_fields: List[ClaimField] = Field(default_factory=list)
    decision_labels: Dict[str, str] = Field(default_factory=default_decision_labels)
    default_decision: str = "REVIEW"
    python_code: str = Field("", description="Human-readable Python rendering (display only)")
    notes: str = ""


class Claim(BaseModel):
    """A claim/record to evaluate. Fields live in `attributes` so any content type works."""
    claim_id: str
    attributes: Dict[str, Any] = Field(default_factory=dict)
    note: Optional[str] = None


class Verdict(BaseModel):
    claim_id: str
    decision: str  # one of DECISIONS
    reason: str
    matched_branch: Optional[str] = None
    failed_criteria: List[str] = Field(default_factory=list)
    citations: List[str] = Field(default_factory=list)
