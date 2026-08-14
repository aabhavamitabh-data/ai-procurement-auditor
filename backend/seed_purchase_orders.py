from backend.database import SessionLocal
from backend.models import Supplier, PurchaseOrder, PurchaseOrderItem


db = SessionLocal()

try:
    apex = db.query(Supplier).filter_by(
        supplier_code="SUP-001"
    ).first()

    northstar = db.query(Supplier).filter_by(
        supplier_code="SUP-002"
    ).first()

    vertex = db.query(Supplier).filter_by(
        supplier_code="SUP-003"
    ).first()

    po1 = PurchaseOrder(
        po_number="PO-1001",
        supplier_id=apex.id,
        order_date="2026-08-01",
        status="open",
        total_amount=5360000,
        items=[
            PurchaseOrderItem(
                description="Business Laptop",
                quantity=100,
                unit_price=50000,
            ),
            PurchaseOrderItem(
                description="24-inch Monitor",
                quantity=20,
                unit_price=18000,
            ),
        ],
    )

    po2 = PurchaseOrder(
        po_number="PO-1002",
        supplier_id=northstar.id,
        order_date="2026-08-03",
        status="open",
        total_amount=250000,
        items=[
            PurchaseOrderItem(
                description="Office Chair",
                quantity=50,
                unit_price=5000,
            ),
        ],
    )

    po3 = PurchaseOrder(
        po_number="PO-1003",
        supplier_id=vertex.id,
        order_date="2026-08-05",
        status="open",
        total_amount=1200000,
        items=[
            PurchaseOrderItem(
                description="Industrial Pump",
                quantity=10,
                unit_price=120000,
            ),
        ],
    )

    db.add_all([po1, po2, po3])
    db.commit()

    print("Purchase orders added successfully!")

finally:
    db.close()