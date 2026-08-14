from backend.database import SessionLocal
from backend.models import PurchaseOrder


db = SessionLocal()

purchase_orders = db.query(PurchaseOrder).all()

print(f"Found {len(purchase_orders)} purchase orders")

for po in purchase_orders:
    print(f"\n{po.po_number}")
    print(f"Supplier ID: {po.supplier_id}")
    print(f"Total: ₹{po.total_amount:,.2f}")

    for item in po.items:
        print(
            f"  - {item.description}: "
            f"{item.quantity} × ₹{item.unit_price:,.2f}"
        )

db.close()