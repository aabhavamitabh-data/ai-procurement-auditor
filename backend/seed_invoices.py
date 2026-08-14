from backend.database import SessionLocal
from backend.models import Supplier, PurchaseOrder, Invoice, InvoiceItem


db = SessionLocal()

try:
    apex = db.query(Supplier).filter_by(
        supplier_code="SUP-001"
    ).first()

    northstar = db.query(Supplier).filter_by(
        supplier_code="SUP-002"
    ).first()

    po1 = db.query(PurchaseOrder).filter_by(
        po_number="PO-1001"
    ).first()

    po2 = db.query(PurchaseOrder).filter_by(
        po_number="PO-1002"
    ).first()

    invoices = [
        Invoice(
            invoice_number="INV-5001",
            supplier_id=apex.id,
            purchase_order_id=po1.id,
            invoice_date="2026-08-11",
            total_amount=5760000,
            status="pending",
            items=[
                InvoiceItem(
                    description="Business Laptop",
                    quantity=100,
                    unit_price=54000,
                ),
                InvoiceItem(
                    description="24-inch Monitor",
                    quantity=20,
                    unit_price=18000,
                ),
            ],
        ),

        Invoice(
            invoice_number="INV-5002",
            supplier_id=northstar.id,
            purchase_order_id=po2.id,
            invoice_date="2026-08-11",
            total_amount=250000,
            status="pending",
            items=[
                InvoiceItem(
                    description="Office Chair",
                    quantity=50,
                    unit_price=5000,
                ),
            ],
        ),

        Invoice(
            invoice_number="INV-5003",
            supplier_id=apex.id,
            purchase_order_id=po1.id,
            invoice_date="2026-08-11",
            total_amount=5760000,
            status="pending",
            items=[
                InvoiceItem(
                    description="Business Laptop",
                    quantity=100,
                    unit_price=54000,
                ),
                InvoiceItem(
                    description="24-inch Monitor",
                    quantity=20,
                    unit_price=18000,
                ),
            ],
        ),
    ]

    for invoice in invoices:
        existing = db.query(Invoice).filter_by(
            invoice_number=invoice.invoice_number
        ).first()

        if not existing:
            db.add(invoice)

    db.commit()

    print("Invoices checked/added successfully!")

finally:
    db.close()