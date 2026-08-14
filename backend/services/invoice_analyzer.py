from backend.models import Invoice, PurchaseOrder, GoodsReceived


def analyze_invoice(
    invoice: Invoice,
    purchase_order: PurchaseOrder,
    goods_received: GoodsReceived,
):
    findings = []

    # Check invoice items against purchase order items
    for invoice_item in invoice.items:

        matching_po_item = next(
            (
                item
                for item in purchase_order.items
                if item.description == invoice_item.description
            ),
            None,
        )

        if not matching_po_item:
            findings.append({
                "type": "ITEM_NOT_IN_PURCHASE_ORDER",
                "severity": "HIGH",
                "description": (
                    f"{invoice_item.description} "
                    "was not found on the purchase order."
                ),
            })
            continue

        # Check price
        if invoice_item.unit_price != matching_po_item.unit_price:
            variance = (
                invoice_item.unit_price
                - matching_po_item.unit_price
            )

            variance_percentage = (
                variance / matching_po_item.unit_price
            ) * 100

            findings.append({
                "type": "PRICE_MISMATCH",
                "severity": "HIGH",
                "description": (
                    f"{invoice_item.description} price does not "
                    "match the purchase order."
                ),
                "expected": matching_po_item.unit_price,
                "actual": invoice_item.unit_price,
                "variance": variance,
                "variance_percentage": variance_percentage,
            })

        # Check quantity received
        matching_received_item = next(
            (
                item
                for item in goods_received.items
                if item.description == invoice_item.description
            ),
            None,
        )

        if matching_received_item:
            if (
                invoice_item.quantity
                > matching_received_item.quantity_received
            ):
                findings.append({
                    "type": "QUANTITY_MISMATCH",
                    "severity": "HIGH",
                    "description": (
                        f"{invoice_item.description} invoice quantity "
                        "exceeds the quantity received."
                    ),
                    "invoiced": invoice_item.quantity,
                    "received": (
                        matching_received_item.quantity_received
                    ),
                })

    if findings:
        status = "REVIEW_REQUIRED"
    else:
        status = "APPROVE_RECOMMENDATION"

    return {
        "invoice_number": invoice.invoice_number,
        "status": status,
        "findings": findings,
    }
