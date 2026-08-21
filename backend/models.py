from sqlalchemy import Column, Integer, String, Float, ForeignKey, Text, DateTime
from sqlalchemy.orm import relationship
from backend.database import Base
from datetime import datetime
from sqlalchemy import Text


class Supplier(Base):
    __tablename__ = "suppliers"

    id = Column(Integer, primary_key=True, index=True)
    supplier_code = Column(String, unique=True, nullable=False)
    name = Column(String, nullable=False)
    category = Column(String)
    payment_terms = Column(String)
    status = Column(String, default="active")


class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"

    id = Column(Integer, primary_key=True, index=True)
    po_number = Column(String, unique=True, nullable=False)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=False)
    order_date = Column(String, nullable=False)
    status = Column(String, default="open")
    total_amount = Column(Float, nullable=False)

    items = relationship(
        "PurchaseOrderItem",
        back_populates="purchase_order",
        cascade="all, delete-orphan"
    )


class PurchaseOrderItem(Base):
    __tablename__ = "purchase_order_items"

    id = Column(Integer, primary_key=True, index=True)
    purchase_order_id = Column(
        Integer,
        ForeignKey("purchase_orders.id"),
        nullable=False
    )
    description = Column(String, nullable=False)
    quantity = Column(Float, nullable=False)
    unit_price = Column(Float, nullable=False)

    purchase_order = relationship(
        "PurchaseOrder",
        back_populates="items"
    )

class GoodsReceived(Base):
    __tablename__ = "goods_received"

    id = Column(Integer, primary_key=True, index=True)
    grn_number = Column(String, unique=True, nullable=False)
    purchase_order_id = Column(
        Integer,
        ForeignKey("purchase_orders.id"),
        nullable=False
    )
    received_date = Column(String, nullable=False)
    status = Column(String, default="received")

    items = relationship(
        "GoodsReceivedItem",
        back_populates="goods_received",
        cascade="all, delete-orphan"
    )


class GoodsReceivedItem(Base):
    __tablename__ = "goods_received_items"

    id = Column(Integer, primary_key=True, index=True)
    goods_received_id = Column(
        Integer,
        ForeignKey("goods_received.id"),
        nullable=False
    )
    description = Column(String, nullable=False)
    quantity_received = Column(Float, nullable=False)

    goods_received = relationship(
        "GoodsReceived",
        back_populates="items"
    )

class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)
    invoice_number = Column(String, unique=True, nullable=False)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=False)
    purchase_order_id = Column(
        Integer,
        ForeignKey("purchase_orders.id"),
        nullable=True
    )
    invoice_date = Column(String, nullable=False)
    total_amount = Column(Float, nullable=False)
    status = Column(String, default="pending")

    items = relationship(
        "InvoiceItem",
        back_populates="invoice",
        cascade="all, delete-orphan"
    )


class InvoiceItem(Base):
    __tablename__ = "invoice_items"

    id = Column(Integer, primary_key=True, index=True)
    invoice_id = Column(
        Integer,
        ForeignKey("invoices.id"),
        nullable=False
    )
    description = Column(String, nullable=False)
    quantity = Column(Float, nullable=False)
    unit_price = Column(Float, nullable=False)

    invoice = relationship(
        "Invoice",
        back_populates="items"
    )
class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)

    invoice_number = Column(String, nullable=False)
    decision = Column(String, nullable=False)
    risk_level = Column(String, nullable=False)

    findings_json = Column(Text, nullable=False)
    evidence_json = Column(Text, nullable=False)
    guardrail_flags_json = Column(Text, nullable=False)
    recommended_action = Column(Text, nullable=False)

    # Human review workflow
    review_status = Column(
        String,
        nullable=False,
        default="PENDING",
    )

    reviewed_by = Column(
        String,
        nullable=True,
    )

    review_comment = Column(
        Text,
        nullable=True,
    )

    reviewed_at = Column(
        DateTime,
        nullable=True,
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
    )