from typing import Any
from pydantic import BaseModel, Field


class AuditFinding(BaseModel):
    type: str
    severity: str
    description: str
    details: dict[str, Any] = Field(default_factory=dict)


class AuditEvidence(BaseModel):
    source: str
    description: str
    details: dict[str, Any] = Field(default_factory=dict)


class AuditResult(BaseModel):
    audit_id: int | None = None
    invoice_number: str
    decision: str
    risk_level: str
    findings: list[AuditFinding] = Field(default_factory=list)
    transactional_evidence: list[AuditEvidence] = Field(default_factory=list)
    policy_evidence: list[AuditEvidence] = Field(default_factory=list)
    guardrail_flags: list[dict[str, Any]] = Field(default_factory=list)
    recommended_action: str