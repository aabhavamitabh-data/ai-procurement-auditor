from typing import Any


def apply_financial_guardrails(
    analysis: dict[str, Any],
) -> dict[str, Any]:

    findings = analysis.get("findings", [])

    guardrail_flags = []

    for finding in findings:

        finding_type = finding.get("type")
        severity = finding.get("severity")

        if severity in {"HIGH", "CRITICAL"}:
            guardrail_flags.append(
                {
                    "rule": "HIGH_RISK_FINDING",
                    "reason": (
                        f"{finding_type} is classified as "
                        f"{severity}."
                    ),
                }
            )

        if finding_type == "QUANTITY_MISMATCH":
            guardrail_flags.append(
                {
                    "rule": "QUANTITY_PROTECTION",
                    "reason": (
                        "Invoice quantity exceeds the "
                        "confirmed received quantity."
                    ),
                }
            )

    if guardrail_flags:
        enforced_status = "HUMAN_REVIEW_REQUIRED"
    else:
        enforced_status = analysis.get(
            "status",
            "REVIEW_REQUIRED",
        )

    return {
        "original_status": analysis.get("status"),
        "enforced_status": enforced_status,
        "guardrail_flags": guardrail_flags,
    }
def enforce_decision(
    agent_decision: str,
    guardrail_result: dict,
) -> str:

    if guardrail_result["guardrail_flags"]:
        return "HUMAN_REVIEW_REQUIRED"

    return agent_decision
