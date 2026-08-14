from backend.database import SessionLocal
from backend.models import Supplier


db = SessionLocal()

suppliers = db.query(Supplier).all()

for supplier in suppliers:
    print(
        supplier.supplier_code,
        "|",
        supplier.name,
        "|",
        supplier.category
    )

db.close()