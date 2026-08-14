from backend.services.invoice_extractor import extract_invoice_from_pdf


pdf_path = "data/INV-5001_Apex_Electronics.pdf"

result = extract_invoice_from_pdf(pdf_path)

print("\n===== EXTRACTED INVOICE =====\n")
print(result.model_dump_json(indent=2))

