from backend.database import SessionLocal
from backend.models import (
    Supplier,
    PurchaseOrder,
    PurchaseOrderItem,
    Invoice,
    InvoiceItem,
    GoodsReceived,
    GoodsReceivedItem,
)


def get_or_create_supplier(db, supplier_code, name, category, payment_terms):
    supplier = db.query(Supplier).filter_by(
        supplier_code=supplier_code
    ).first()

    if supplier:
        return supplier

    supplier = Supplier(
        supplier_code=supplier_code,
        name=name,
        category=category,
        payment_terms=payment_terms,
        status="active",
    )

    db.add(supplier)
    db.flush()

    return supplier


def get_or_create_purchase_order(
    db,
    po_number,
    supplier_id,
    order_date,
    status,
    total_amount,
    items,
):
    purchase_order = db.query(PurchaseOrder).filter_by(
        po_number=po_number
    ).first()

    if purchase_order:
        return purchase_order

    purchase_order = PurchaseOrder(
        po_number=po_number,
        supplier_id=supplier_id,
        order_date=order_date,
        status=status,
        total_amount=total_amount,
        items=[
            PurchaseOrderItem(
                description=item["description"],
                quantity=item["quantity"],
                unit_price=item["unit_price"],
            )
            for item in items
        ],
    )

    db.add(purchase_order)
    db.flush()

    return purchase_order


def get_or_create_invoice(
    db,
    invoice_number,
    supplier_id,
    purchase_order_id,
    invoice_date,
    total_amount,
    items,
):
    invoice = db.query(Invoice).filter_by(
        invoice_number=invoice_number
    ).first()

    if invoice:
        return invoice

    invoice = Invoice(
        invoice_number=invoice_number,
        supplier_id=supplier_id,
        purchase_order_id=purchase_order_id,
        invoice_date=invoice_date,
        total_amount=total_amount,
        status="pending",
        items=[
            InvoiceItem(
                description=item["description"],
                quantity=item["quantity"],
                unit_price=item["unit_price"],
            )
            for item in items
        ],
    )

    db.add(invoice)
    db.flush()

    return invoice


def get_or_create_grn(
    db,
    grn_number,
    purchase_order_id,
    received_date,
    status,
    items,
):
    grn = db.query(GoodsReceived).filter_by(
        grn_number=grn_number
    ).first()

    if grn:
        return grn

    grn = GoodsReceived(
        grn_number=grn_number,
        purchase_order_id=purchase_order_id,
        received_date=received_date,
        status=status,
        items=[
            GoodsReceivedItem(
                description=item["description"],
                quantity_received=item["quantity_received"],
            )
            for item in items
        ],
    )

    db.add(grn)
    db.flush()

    return grn


def seed_demo_data():
    db = SessionLocal()

    try:
        apex = get_or_create_supplier(
            db,
            "SUP-001",
            "Apex Electronics",
            "Electronics",
            "Net 30",
        )

        northstar = get_or_create_supplier(
            db,
            "SUP-002",
            "Northstar Office Supplies",
            "Office Supplies",
            "Net 30",
        )

        vertex = get_or_create_supplier(
            db,
            "SUP-003",
            "Vertex Industrial",
            "Industrial Equipment",
            "Net 45",
        )

        po1 = get_or_create_purchase_order(
            db,
            "PO-1001",
            apex.id,
            "2026-08-01",
            "open",
            5360000,
            [
                {
                    "description": "Business Laptop",
                    "quantity": 100,
                    "unit_price": 50000,
                },
                {
                    "description": "24-inch Monitor",
                    "quantity": 20,
                    "unit_price": 18000,
                },
            ],
        )

        po2 = get_or_create_purchase_order(
            db,
            "PO-1002",
            northstar.id,
            "2026-08-03",
            "open",
            250000,
            [
                {
                    "description": "Office Chair",
                    "quantity": 50,
                    "unit_price": 5000,
                },
            ],
        )

        po3 = get_or_create_purchase_order(
            db,
            "PO-1003",
            vertex.id,
            "2026-08-05",
            "open",
            1200000,
            [
                {
                    "description": "Industrial Pump",
                    "quantity": 10,
                    "unit_price": 120000,
                },
            ],
        )

        invoice_items = [
            {
                "description": "Business Laptop",
                "quantity": 100,
                "unit_price": 54000,
            },
            {
                "description": "24-inch Monitor",
                "quantity": 20,
                "unit_price": 18000,
            },
        ]

        get_or_create_invoice(
            db,
            "INV-5001",
            apex.id,
            po1.id,
            "2026-08-11",
            5760000,
            invoice_items,
        )

        get_or_create_invoice(
            db,
            "INV-5003",
            apex.id,
            po1.id,
            "2026-08-11",
            5760000,
            invoice_items,
        )

        get_or_create_grn(
            db,
            "GRN-1001",
            po1.id,
            "2026-08-08",
            "received",
            [
                {
                    "description": "Business Laptop",
                    "quantity_received": 100,
                },
                {
                    "description": "24-inch Monitor",
                    "quantity_received": 20,
                },
            ],
        )

        db.commit()

        print("Demo data seeded successfully.")
        print("Suppliers: SUP-001, SUP-002, SUP-003")
        print("Purchase orders: PO-1001, PO-1002, PO-1003")
        print("Invoices: INV-5001, INV-5003")
        print("Goods received: GRN-1001")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_demo_data()
    

    