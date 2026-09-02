from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime
import json 

import os
import tempfile

from backend.agent.agent import investigate_extracted_invoice

from backend.database import SessionLocal,Base,engine
from backend.models import (
    Invoice,
    PurchaseOrder,
    GoodsReceived,
    AuditLog,
)
Base.metadata.create_all(bind=engine)
if os.getenv("SEED_DEMO_DATA", "").lower() == "true":
    from backend.seed_demo import seed_demo_data
    seed_demo_data()

from backend.services.invoice_analyzer import analyze_invoice
from backend.services.invoice_extractor import extract_invoice_from_pdf


app = FastAPI(title="AI Procurement Auditor")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://ai-procurement-auditor.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
class ReviewRequest(BaseModel):
    status: str
    reviewed_by: str
    comment: str | None = None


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


@app.post("/audit/invoice")
async def audit_invoice(file: UploadFile = File(...)):

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="No file provided."
        )

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF invoices are supported."
        )

    temp_path = None

    try:
        pdf_bytes = await file.read()

        if not pdf_bytes:
            raise HTTPException(
                status_code=400,
                detail="Uploaded PDF is empty."
            )

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".pdf",
        ) as temp_file:

            temp_file.write(pdf_bytes)
            temp_path = temp_file.name

        invoice_data = extract_invoice_from_pdf(
            temp_path
        )

        result = investigate_extracted_invoice(
            invoice_data
        )

        return result.model_dump()

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Invoice audit failed: {str(exc)}"
        )

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
@app.get("/audits")
def get_audits():

    db = SessionLocal()

    try:
        audits = (
            db.query(AuditLog)
            .order_by(AuditLog.created_at.desc())
            .limit(10)
            .all()
        )

        return [
    {
        "id": audit.id,
        "invoice_number": audit.invoice_number,
        "decision": audit.decision,
        "risk_level": audit.risk_level,
        "review_status": audit.review_status,
        "reviewed_by": audit.reviewed_by,
        "review_comment": audit.review_comment,
        "reviewed_at": audit.reviewed_at,
        "recommended_action": audit.recommended_action,
        "created_at": audit.created_at,
    }
    for audit in audits
]

    finally:
        db.close()
@app.get("/audits/{audit_id}")
def get_audit(audit_id: int):

    db = SessionLocal()

    try:
        audit = (
            db.query(AuditLog)
            .filter(AuditLog.id == audit_id)
            .first()
        )

        if not audit:
            raise HTTPException(
                status_code=404,
                detail="Audit record not found"
            )

        return {
            "id": audit.id,
            "invoice_number": audit.invoice_number,
            "decision": audit.decision,
            "risk_level": audit.risk_level,

            # Human review information
            "review_status": audit.review_status,
            "reviewed_by": audit.reviewed_by,
            "review_comment": audit.review_comment,
            "reviewed_at": audit.reviewed_at,

            "findings": json.loads(
                audit.findings_json
            ),
            "evidence": json.loads(
                audit.evidence_json
            ),
            "guardrail_flags": json.loads(
                audit.guardrail_flags_json
            ),
            "recommended_action": audit.recommended_action,
            "created_at": audit.created_at,
        }

    finally:
        db.close()
@app.post("/audits/{audit_id}/review")
def review_audit(
    audit_id: int,
    review: ReviewRequest,
):
    allowed_statuses = {
        "APPROVED",
        "REJECTED",
        "ON_HOLD",
    }

    if review.status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail=(
                "Invalid review status. "
                "Use APPROVED, REJECTED, or ON_HOLD."
            ),
        )

    db = SessionLocal()

    try:
        audit = (
            db.query(AuditLog)
            .filter(AuditLog.id == audit_id)
            .first()
        )

        if not audit:
            raise HTTPException(
                status_code=404,
                detail="Audit record not found",
            )

        audit.review_status = review.status
        audit.reviewed_by = review.reviewed_by
        audit.review_comment = review.comment
        audit.reviewed_at = datetime.utcnow()

        db.commit()
        db.refresh(audit)

        return {
            "id": audit.id,
            "invoice_number": audit.invoice_number,
            "decision": audit.decision,
            "risk_level": audit.risk_level,
            "review_status": audit.review_status,
            "reviewed_by": audit.reviewed_by,
            "review_comment": audit.review_comment,
            "reviewed_at": audit.reviewed_at,
        }

    finally:
        db.close()