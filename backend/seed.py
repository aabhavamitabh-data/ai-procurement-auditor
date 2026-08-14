from backend.database import SessionLocal
from backend.models import Supplier


suppliers = [
    Supplier(
        supplier_code="SUP-001",
        name="Apex Electronics",
        category="Electronics",
        payment_terms="Net 30",
    ),
    Supplier(
        supplier_code="SUP-002",
        name="Northstar Office Supplies",
        category="Office Supplies",
        payment_terms="Net 30",
    ),
    Supplier(
        supplier_code="SUP-003",
        name="Vertex Industrial",
        category="Industrial Equipment",
        payment_terms="Net 45",
    ),
    Supplier(
        supplier_code="SUP-004",
        name="Greenline Packaging",
        category="Packaging",
        payment_terms="Net 30",
    ),
    Supplier(
        supplier_code="SUP-005",
        name="Summit Software Solutions",
        category="Software",
        payment_terms="Net 30",
    ),
]


db = SessionLocal()

try:
    db.add_all(suppliers)
    db.commit()
    print("Suppliers added successfully!")

finally:
    db.close()
    