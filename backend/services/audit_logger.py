import json

from backend.database import SessionLocal
from backend.models import AuditLog


def save_audit_result(audit_result):

    db = SessionLocal()

    try:
        evidence = (
            audit_result.transactional_evidence
            + audit_result.policy_evidence
        )

        log = AuditLog(
            invoice_number=audit_result.invoice_number,
            decision=audit_result.decision,
            risk_level=audit_result.risk_level,
            findings_json=json.dumps(
                [
                    finding.model_dump()
                    for finding in audit_result.findings
                ]
            ),
            evidence_json=json.dumps(
                [
                    item.model_dump()
                    for item in evidence
                ]
            ),
            guardrail_flags_json=json.dumps(
                audit_result.guardrail_flags
            ),
            recommended_action=audit_result.recommended_action,
        )

        db.add(log)
        db.commit()
        db.refresh(log)

        return log.id

    finally:
        db.close()
        