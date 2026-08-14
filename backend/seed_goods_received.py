from backend.database import SessionLocal
from backend.models import (
    PurchaseOrder,
    GoodsReceived,
    GoodsReceivedItem,
)


db = SessionLocal()

try:
    po1 = db.query(PurchaseOrder).filter_by(
        po_number="PO-1001"
    ).first()

    po2 = db.query(PurchaseOrder).filter_by(
        po_number="PO-1002"
    ).first()

    po3 = db.query(PurchaseOrder).filter_by(
        po_number="PO-1003"
    ).first()

    grn1 = GoodsReceived(
        grn_number="GRN-1001",
        purchase_order_id=po1.id,
        received_date="2026-08-08",
        status="received",
        items=[
            GoodsReceivedItem(
                description="Business Laptop",
                quantity_received=100,
            ),
            GoodsReceivedItem(
                description="24-inch Monitor",
                quantity_received=20,
            ),
        ],
    )

    grn2 = GoodsReceived(
        grn_number="GRN-1002",
        purchase_order_id=po2.id,
        received_date="2026-08-09",
        status="partially_received",
        items=[
            GoodsReceivedItem(
                description="Office Chair",
                quantity_received=45,
            ),
        ],
    )

    grn3 = GoodsReceived(
        grn_number="GRN-1003",
        purchase_order_id=po3.id,
        received_date="2026-08-10",
        status="received",
        items=[
            GoodsReceivedItem(
                description="Industrial Pump",
                quantity_received=10,
            ),
        ],
    )

    db.add_all([grn1, grn2, grn3])
    db.commit()

    print("Goods received records added successfully!")

finally:
    db.close()
    