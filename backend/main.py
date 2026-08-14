from fastapi import FastAPI, HTTPException
from backend.agent.agent import investigate_invoice

from backend.database import SessionLocal
from backend.models import Invoice, PurchaseOrder, GoodsReceived
from backend.services.invoice_analyzer import analyze_invoice


app = FastAPI(title="AI Procurement Auditor")


@app.get("/")
def home():
    return {"message": "AI Procurement Auditor is running!"}


@app.get("/invoices/{invoice_number}/analyze")
def analyze_invoice_endpoint(invoice_number: str):

    db = SessionLocal()

    try:
        invoice = db.query(Invoice).filter_by(
            invoice_number=invoice_number
        ).first()

        if not invoice:
            raise HTTPException(
                status_code=404,
                detail="Invoice not found"
            )

        purchase_order = db.query(PurchaseOrder).filter_by(
            id=invoice.purchase_order_id
        ).first()

        if not purchase_order:
            raise HTTPException(
                status_code=404,
                detail="Purchase order not found"
            )

        goods_received = db.query(GoodsReceived).filter_by(
            purchase_order_id=purchase_order.id
        ).first()

        if not goods_received:
            raise HTTPException(
                status_code=404,
                detail="Goods received record not found"
            )

        return analyze_invoice(
            invoice,
            purchase_order,
            goods_received,
        )

    finally:
        db.close() 
@app.get("/agent/investigate/{invoice_number}")
def investigate_invoice_endpoint(invoice_number: str):

    result = investigate_invoice(invoice_number)

    return {
        "invoice_number": invoice_number,
        "agent_response": result,
    }
 