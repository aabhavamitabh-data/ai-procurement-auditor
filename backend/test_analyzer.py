from backend.database import SessionLocal
from backend.models import Invoice, PurchaseOrder, GoodsReceived
from backend.services.invoice_analyzer import analyze_invoice


db = SessionLocal()

invoice = db.query(Invoice).filter_by(
    invoice_number="INV-5002"
).first()

purchase_order = db.query(PurchaseOrder).filter_by(
    id=invoice.purchase_order_id
).first()

goods_received = db.query(GoodsReceived).filter_by(
    purchase_order_id=purchase_order.id
).first()

result = analyze_invoice(
    invoice,
    purchase_order,
    goods_received,
)

print(result)

db.close()