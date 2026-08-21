import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types
from backend.agent.tool_executor import execute_tool

from backend.agent.tools import (
    get_invoice,
    get_purchase_order,
    get_goods_received,
    check_duplicate_invoice,
    analyze_invoice,
    search_procurement_knowledge,
)

from backend.services.audit_logger import save_audit_result
from backend.services.audit_models import AuditResult
from backend.services.guardrails import (
    apply_financial_guardrails,
    enforce_decision,
)


load_dotenv()


client = genai.Client(
    vertexai=True,
    project=os.getenv("GOOGLE_CLOUD_PROJECT"),
    location=os.getenv("GOOGLE_CLOUD_LOCATION"),
)
MAX_AGENT_TURNS = 10
MAX_TOOL_CALLS = 12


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




def investigate_extracted_invoice(invoice_data):
    """
    Production-style investigation path.

    Deterministic transactional checks are performed directly.
    Semantic search is performed only when policy/contract evidence
    is required.
    The LLM is used once for final evidence synthesis.
    """

    investigation_start = time.perf_counter()

    # ---------------------------------------------------------
    # 1. DETERMINISTIC TRANSACTIONAL INVESTIGATION
    # ---------------------------------------------------------

    transactional_evidence = []
    raw_findings = []

    invoice_number = invoice_data.invoice_number
    po_number = invoice_data.purchase_order_number

    # ---------------------------------------------------------
    # Invoice
    # ---------------------------------------------------------

    try:
        invoice_result = execute_tool(
            "get_invoice",
            {
                "invoice_number": invoice_number
            },
        )

        transactional_evidence.append(
            {
                "source": "get_invoice",
                "description": (
                    f"Retrieved invoice details for {invoice_number}."
                ),
                "details": invoice_result,
            }
        )

    except Exception:
        # The uploaded invoice may not exist in the database yet.
        # In that case, use the extracted invoice as the transactional
        # source of truth.
        transactional_evidence.append(
            {
                "source": "uploaded_invoice",
                "description": (
                    "Invoice details extracted directly from "
                    "the uploaded document."
                ),
                "details": invoice_data.model_dump(),
            }
        )

    # ---------------------------------------------------------
    # Duplicate check
    # ---------------------------------------------------------

    try:
        duplicate_result = execute_tool(
            "check_duplicate_invoice",
            {
                "invoice_number": invoice_number
            },
        )

        transactional_evidence.append(
            {
                "source": "check_duplicate_invoice",
                "description": (
                    "Result of deterministic duplicate invoice check."
                ),
                "details": duplicate_result,
            }
        )

        if duplicate_result.get("duplicate_found"):
            for duplicate in duplicate_result.get(
                "possible_duplicates",
                []
            ):
                raw_findings.append(
                    {
                        "type": "POSSIBLE_DUPLICATE_INVOICE",
                        "severity": "HIGH",
                        "description": (
                            f"Invoice {invoice_number} has a possible "
                            f"duplicate invoice "
                            f"{duplicate.get('invoice_number')}."
                        ),
                        "details": duplicate,
                    }
                )

    except Exception as exc:
        transactional_evidence.append(
            {
                "source": "check_duplicate_invoice",
                "description": "Duplicate check failed.",
                "details": {
                    "error": str(exc)
                },
            }
        )

    # ---------------------------------------------------------
    # Purchase order
    # ---------------------------------------------------------

    po_result = None

    if po_number:
        try:
            po_result = execute_tool(
                "get_purchase_order",
                {
                    "po_number": po_number
                },
            )

            transactional_evidence.append(
                {
                    "source": "get_purchase_order",
                    "description": (
                        f"Retrieved purchase order details for "
                        f"{po_number}."
                    ),
                    "details": po_result,
                }
            )

        except Exception as exc:
            transactional_evidence.append(
                {
                    "source": "get_purchase_order",
                    "description": "Purchase order lookup failed.",
                    "details": {
                        "error": str(exc)
                    },
                }
            )

    # ---------------------------------------------------------
    # Goods received
    # ---------------------------------------------------------

    if po_number:
        try:
            grn_result = execute_tool(
                "get_goods_received",
                {
                    "po_number": po_number
                },
            )

            transactional_evidence.append(
                {
                    "source": "get_goods_received",
                    "description": (
                        f"Retrieved goods received details for "
                        f"{po_number}."
                    ),
                    "details": grn_result,
                }
            )

        except Exception as exc:
            transactional_evidence.append(
                {
                    "source": "get_goods_received",
                    "description": "Goods received lookup failed.",
                    "details": {
                        "error": str(exc)
                    },
                }
            )

    # ---------------------------------------------------------
    # Deterministic invoice analysis
    # ---------------------------------------------------------

    try:
        analysis_result = execute_tool(
            "analyze_invoice",
            {
                "invoice_number": invoice_number
            },
        )

        transactional_evidence.append(
            {
                "source": "analyze_invoice",
                "description": (
                    "Deterministic invoice analysis."
                ),
                "details": analysis_result,
            }
        )

        if analysis_result.get("findings"):
            raw_findings.extend(
                analysis_result["findings"]
            )

    except Exception as exc:
        transactional_evidence.append(
            {
                "source": "analyze_invoice",
                "description": "Invoice analysis failed.",
                "details": {
                    "error": str(exc)
                },
            }
        )

    # ---------------------------------------------------------
    # Additional deterministic total calculation
    # ---------------------------------------------------------

    if po_result:
        po_total = po_result.get("total_amount")

        if po_total is not None:
            actual_total = invoice_data.total_amount
            discrepancy = actual_total - po_total

            if abs(discrepancy) > 0.01:
                raw_findings.append(
                    {
                        "type": "TOTAL_AMOUNT_MISMATCH",
                        "severity": "HIGH",
                        "description": (
                            "Invoice total does not match the "
                            "purchase order total."
                        ),
                        "details": {
                            "invoice_total": actual_total,
                            "po_total": po_total,
                            "discrepancy": discrepancy,
                        },
                    }
                )

    # ---------------------------------------------------------
    # 2. SEMANTIC POLICY / CONTRACT SEARCH
    # ---------------------------------------------------------

    policy_evidence = []

    if raw_findings:

        semantic_query = f"""
        Procurement audit policy and contract evidence for:

        Supplier:
        {invoice_data.supplier_name}

        Invoice:
        {invoice_number}

        Purchase Order:
        {po_number}

        Findings:
        {raw_findings}

        Find relevant:
        - duplicate invoice policies
        - price variance thresholds
        - approval requirements
        - payment hold rules
        - supplier contract pricing requirements
        - duplicate submission restrictions
        - procurement manager escalation rules

        Return only evidence relevant to this invoice investigation.
        """

        semantic_start = time.perf_counter()

        try:
            policy_result = execute_tool(
                "search_procurement_knowledge",
                {
                    "query": semantic_query
                },
            )

            semantic_latency = (
                time.perf_counter() - semantic_start
            )

            print(
                f"[SEMANTIC SEARCH] "
                f"{semantic_latency:.3f}s"
            )

            policy_evidence = policy_result

        except Exception as exc:
            policy_evidence = [
                {
                    "source": "semantic_search",
                    "description": "Policy search failed.",
                    "details": {
                        "error": str(exc)
                    },
                }
            ]

    # ---------------------------------------------------------
    # 3. SINGLE LLM SYNTHESIS
    # ---------------------------------------------------------

    synthesis_prompt = f"""
You are the final audit decision engine for a procurement system.

Produce a structured audit result from the evidence below.

IMPORTANT:

- Do not invent financial information.
- Do not invent policies.
- Do not invent contract terms.
- Transactional evidence comes from structured systems.
- Policy evidence comes from semantic procurement knowledge search.
- If a policy was not retrieved, do not claim that the policy exists.
- Use the deterministic findings as the primary source for financial discrepancies.
- A HIGH or CRITICAL finding must not be automatically approved.

UPLOADED INVOICE:

{invoice_data.model_dump_json(indent=2)}

TRANSACTIONAL EVIDENCE:

{transactional_evidence}

DETERMINISTIC FINDINGS:

{raw_findings}

POLICY / CONTRACT EVIDENCE:

{policy_evidence}

Return:

- invoice_number
- decision
- risk_level
- findings
- transactional_evidence
- policy_evidence
- recommended_action

The final answer must clearly distinguish:

1. Transactional evidence
2. Organizational policy / contract evidence

Choose the safest evidence-supported decision.
"""

    model_start = time.perf_counter()

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=synthesis_prompt,
        config={
            "system_instruction": SYSTEM_INSTRUCTION,
            "response_mime_type": "application/json",
            "response_schema": AuditResult,
        },
    )

    model_latency = time.perf_counter() - model_start

    print(
        f"[MODEL] Final synthesis: "
        f"{model_latency:.3f}s"
    )

    audit_result = AuditResult.model_validate_json(
        response.text
    )


    deterministic_details = {}

    for finding in raw_findings:
        finding_type = finding.get("type")

        if not finding_type:
            continue

        details = finding.get("details")

        if isinstance(details, dict) and details:
            deterministic_details[finding_type] = details
        else:
            deterministic_details[finding_type] = {
                key: value
                for key, value in finding.items()
                if key not in {
                    "type",
                    "severity",
                    "description",
                    "details",
                }
            }

    for finding in audit_result.findings:
        if finding.type in deterministic_details:
            finding.details = deterministic_details[
                finding.type
            ]
    # ---------------------------------------------------------
    # 4. FINANCIAL GUARDRAILS
    # ---------------------------------------------------------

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

    # ---------------------------------------------------------
    # 5. AUDIT LOG
    # ---------------------------------------------------------

    audit_id = save_audit_result(audit_result)

    audit_result.audit_id = audit_id

    # ---------------------------------------------------------
    # 6. LATENCY
    # ---------------------------------------------------------

    total_latency = (
        time.perf_counter() - investigation_start
    )

    print(
        f"[LATENCY] Total investigation: "
        f"{total_latency:.3f}s"
    )

    return audit_result
 