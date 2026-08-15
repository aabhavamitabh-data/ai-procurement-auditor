from backend.services.audit_logger import save_audit_result
from backend.services.audit_models import AuditResult


test_result = AuditResult(
    invoice_number="TEST-001",
    decision="HUMAN_REVIEW_REQUIRED",
    risk_level="HIGH",
    findings=[],
    transactional_evidence=[],
    policy_evidence=[],
    guardrail_flags=[],
    recommended_action="Test audit record.",
)


audit_id = save_audit_result(test_result)

print(f"Audit record created: {audit_id}")
