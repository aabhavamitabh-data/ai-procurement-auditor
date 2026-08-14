from backend.services.guardrails import apply_financial_guardrails


test_analysis = {
    "invoice_number": "INV-5001",
    "status": "REVIEW_REQUIRED",
    "findings": [
        {
            "type": "PRICE_MISMATCH",
            "severity": "HIGH",
            "expected": 50000,
            "actual": 54000,
            "variance": 4000,
            "variance_percentage": 8,
        }
    ],
}


result = apply_financial_guardrails(test_analysis)

print(result)
