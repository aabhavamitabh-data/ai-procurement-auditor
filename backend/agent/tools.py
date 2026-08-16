from backend.database import SessionLocal
from backend.models import Invoice


def get_invoice(invoice_number: str):
    db = SessionLocal()

    try:
        invoice = db.query(Invoice).filter_by(
            invoice_number=invoice_number
        ).first()

        if not invoice:
            return {
                "error": "Invoice not found"
            }

        return {
            "invoice_number": invoice.invoice_number,
            "supplier_id": invoice.supplier_id,
            "purchase_order_id": invoice.purchase_order_id,
            "invoice_date": invoice.invoice_date,
            "total_amount": invoice.total_amount,
            "status": invoice.status,
            "items": [
                {
                    "description": item.description,
                    "quantity": item.quantity,
                    "unit_price": item.unit_price,
                }
                for item in invoice.items
            ],
        }

    finally:
        db.close()
def get_purchase_order(po_number: str):
    from backend.models import PurchaseOrder

    db = SessionLocal()

    try:
        purchase_order = db.query(PurchaseOrder).filter_by(
            po_number=po_number
        ).first()

        if not purchase_order:
            return {
                "error": "Purchase order not found"
            }

        return {
            "po_number": purchase_order.po_number,
            "supplier_id": purchase_order.supplier_id,
            "order_date": purchase_order.order_date,
            "status": purchase_order.status,
            "total_amount": purchase_order.total_amount,
            "items": [
                {
                    "description": item.description,
                    "quantity": item.quantity,
                    "unit_price": item.unit_price,
                }
                for item in purchase_order.items
            ],
        }

    finally:
        db.close()

def get_goods_received(po_number: str):
    from backend.models import PurchaseOrder, GoodsReceived

    db = SessionLocal()

    try:
        purchase_order = db.query(PurchaseOrder).filter_by(
            po_number=po_number
        ).first()

        if not purchase_order:
            return {
                "error": "Purchase order not found"
            }

        goods_received = db.query(GoodsReceived).filter_by(
            purchase_order_id=purchase_order.id
        ).first()

        if not goods_received:
            return {
                "error": "Goods received record not found"
            }

        return {
            "grn_number": goods_received.grn_number,
            "po_number": po_number,
            "received_date": goods_received.received_date,
            "status": goods_received.status,
            "items": [
                {
                    "description": item.description,
                    "quantity_received": item.quantity_received,
                }
                for item in goods_received.items
            ],
        }

    finally:
        db.close()

def check_duplicate_invoice(invoice_number: str):
    from backend.models import Invoice

    db = SessionLocal()

    try:
        invoice = db.query(Invoice).filter_by(
            invoice_number=invoice_number
        ).first()

        if not invoice:
            return {
                "error": "Invoice not found"
            }

        possible_duplicates = (
            db.query(Invoice)
            .filter(
                Invoice.supplier_id == invoice.supplier_id,
                Invoice.total_amount == invoice.total_amount,
                Invoice.id != invoice.id,
            )
            .all()
        )

        return {
            "invoice_number": invoice_number,
            "possible_duplicates": [
                {
                    "invoice_number": duplicate.invoice_number,
                    "total_amount": duplicate.total_amount,
                    "purchase_order_id": duplicate.purchase_order_id,
                }
                for duplicate in possible_duplicates
            ],
            "duplicate_found": len(possible_duplicates) > 0,
        }

    finally:
        db.close()

def analyze_invoice(invoice_number: str):
    from backend.models import Invoice, PurchaseOrder, GoodsReceived
    from backend.services.invoice_analyzer import analyze_invoice as run_analysis

    db = SessionLocal()

    try:
        invoice = db.query(Invoice).filter_by(
            invoice_number=invoice_number
        ).first()

        if not invoice:
            return {
                "error": "Invoice not found"
            }

        purchase_order = db.query(PurchaseOrder).filter_by(
            id=invoice.purchase_order_id
        ).first()

        if not purchase_order:
            return {
                "error": "Purchase order not found"
            }

        goods_received = db.query(GoodsReceived).filter_by(
            purchase_order_id=purchase_order.id
        ).first()

        if not goods_received:
            return {
                "error": "Goods received record not found"
            }

        return run_analysis(
            invoice,
            purchase_order,
            goods_received,
        )

    finally:
        db.close()

def search_procurement_knowledge(query: str):
    from backend.services.knowledge_base import search_knowledge

    results = search_knowledge(
        query=query,
        top_k=3,
    )

    return {
        "query": query,
        "results": results,
    }

TOOL_REGISTRY = {
    "get_invoice": get_invoice,
    "get_purchase_order": get_purchase_order,
    "get_goods_received": get_goods_received,
    "check_duplicate_invoice": check_duplicate_invoice,
    "analyze_invoice": analyze_invoice,
    "search_procurement_knowledge": search_procurement_knowledge,
}