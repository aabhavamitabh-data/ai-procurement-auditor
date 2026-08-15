import os
from backend.services.guardrails import (
    apply_financial_guardrails,
    enforce_decision,
)

from dotenv import load_dotenv
from google import genai
from backend.services.audit_models import AuditResult
from backend.services.guardrails import apply_financial_guardrails

from backend.agent.tools import (
    get_invoice,
    get_purchase_order,
    get_goods_received,
    check_duplicate_invoice,
    analyze_invoice,
    search_procurement_knowledge,
)


load_dotenv()


client = genai.Client(
    vertexai=True,
    project=os.getenv("GOOGLE_CLOUD_PROJECT"),
    location=os.getenv("GOOGLE_CLOUD_LOCATION"),
)


SYSTEM_INSTRUCTION = """
You are an AI Procurement Auditor.

Your job is to investigate supplier invoices and determine
whether they should be approved or sent for human review.

You have access to tools that allow you to:

1. Retrieve invoice information.
2. Retrieve purchase order information.
3. Retrieve goods received information.
4. Check whether an invoice may be a duplicate.
5. Perform deterministic invoice analysis.

You should investigate invoices using the available tools
rather than guessing.

Always base your conclusions on evidence returned by the tools.

Never invent financial information.

If you find a discrepancy, clearly explain:
- what was expected
- what actually happened
- the size of the discrepancy
- why it matters

If there is any significant discrepancy or possible duplicate,
recommend human review.

Your final response should contain:
- Decision
- Key findings
- Evidence
- Recommended action
Use search_procurement_knowledge when you need information
from organizational policies, supplier contracts, approval
rules, procedures, or other unstructured procurement knowledge.

Use the structured database tools for exact transactional
information such as invoices, purchase orders, suppliers,
and goods received.

Do not use semantic search when an exact transactional lookup
is required.

When a financial discrepancy is found, consider searching
the procurement knowledge base to determine whether the
discrepancy violates a policy, contract, or approval rule.

For any HIGH or CRITICAL finding, you must search the
procurement knowledge base for relevant policies, approval
rules, contracts, or procedures before producing the final
recommendation.

The final recommendation must distinguish between:

1. Transactional evidence from structured records.
2. Organizational policy or contract evidence from semantic search.

Do not claim that a policy or contract requires an action
unless that information was retrieved from the knowledge base.
"""


def investigate_invoice(invoice_number: str):
    

    chat = client.chats.create(
        model="gemini-2.5-flash",
        config={
            "system_instruction": SYSTEM_INSTRUCTION,
            "tools": [
                get_invoice,
                get_purchase_order,
                get_goods_received,
                check_duplicate_invoice,
                analyze_invoice,
                search_procurement_knowledge,
            ],
            "response_mime_type": "application/json",
            "response_schema": AuditResult,
        },
    )

    response = chat.send_message(
    f"""
    Investigate this newly uploaded invoice.

    Extracted invoice information:

    {invoice_data.model_dump_json(indent=2)}

    Use the available procurement tools to investigate it.

    Return a structured audit result containing:

    - invoice_number
    - decision
    - risk_level
    - findings
    - transactional_evidence
    - policy_evidence
    - recommended_action

    For findings, include the type, severity, description,
    and relevant numerical details.

    Clearly distinguish transactional evidence from
    organizational policy or contract evidence.

    Do not invent evidence.
    """
)


    return AuditResult.model_validate_json(response.text)

def investigate_extracted_invoice(invoice_data):

    chat = client.chats.create(
        model="gemini-2.5-flash",
        config={
            "system_instruction": SYSTEM_INSTRUCTION,
            "tools": [
                get_invoice,
                get_purchase_order,
                get_goods_received,
                check_duplicate_invoice,
                analyze_invoice,
                search_procurement_knowledge,
            ],
            "response_mime_type": "application/json",
            "response_schema": AuditResult,
        },
    )

    response = chat.send_message(
        f"""
        Investigate this newly uploaded invoice.

        Extracted invoice information:

        {invoice_data.model_dump_json(indent=2)}

        Use the available procurement tools to investigate it.

        Return a structured audit result containing:

        - invoice_number
        - decision
        - risk_level
        - findings
        - transactional_evidence
        - policy_evidence
        - recommended_action

        For findings, include the type, severity, description,
        and relevant numerical details.

        Clearly distinguish transactional evidence from
        organizational policy or contract evidence.

        Do not invent evidence.
        """
    )

    audit_result = AuditResult.model_validate_json(response.text)

    analysis_for_guardrails = {
        "status": audit_result.decision,
        "findings": [
            {
                "type": finding.type,
                "severity": finding.severity,
                "description": finding.description,
                **finding.details,
            }
            for finding in audit_result.findings
        ],
    }

    guardrail_result = apply_financial_guardrails(
        analysis_for_guardrails
    )

    audit_result.guardrail_flags = (
        guardrail_result["guardrail_flags"]
    )

    audit_result.decision = enforce_decision(
    audit_result.decision,
    guardrail_result,
)

    return audit_result

    chat = client.chats.create(
        model="gemini-2.5-flash",
        config={
            "system_instruction": SYSTEM_INSTRUCTION,
            "tools": [
                get_invoice,
                get_purchase_order,
                get_goods_received,
                check_duplicate_invoice,
                analyze_invoice,
                search_procurement_knowledge,
            ],
        },
    )

    response = chat.send_message(
        f"""
        Investigate this newly uploaded invoice.

        Extracted invoice information:

        {invoice_data.model_dump_json(indent=2)}

        Use the available procurement tools to verify the
        invoice against the organization's records.

        Determine whether the invoice should be approved
        or sent for human review.
        """
    )

    return response.text 
