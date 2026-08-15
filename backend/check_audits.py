from backend.database import SessionLocal
from backend.models import AuditLog


db = SessionLocal()

audits = db.query(AuditLog).all()

print(f"Found {len(audits)} audit records")

for audit in audits:
    print()
    print("ID:", audit.id)
    print("Invoice:", audit.invoice_number)
    print("Decision:", audit.decision)
    print("Risk:", audit.risk_level)
    print("Created:", audit.created_at)

db.close()
