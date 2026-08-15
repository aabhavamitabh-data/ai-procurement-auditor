from backend.services.invoice_extractor import extract_invoice_from_pdf
from backend.agent.agent import investigate_extracted_invoice


pdf_path = "data/INV-5001_Apex_Electronics.pdf"


invoice_data = extract_invoice_from_pdf(pdf_path)

print("\n===== EXTRACTED INVOICE =====\n")
print(invoice_data.model_dump_json(indent=2))


print("\n===== AGENT INVESTIGATION =====\n")

result = investigate_extracted_invoice(invoice_data)

print("\n===== FINAL AUDIT RESULT =====\n")

print(result.model_dump_json(indent=2))
