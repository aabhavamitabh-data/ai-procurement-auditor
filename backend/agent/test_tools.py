from backend.agent.tools import (
    get_invoice,
    get_purchase_order,
    get_goods_received,
    check_duplicate_invoice,
    analyze_invoice,
)


invoice = get_invoice("INV-5001")

print("INVOICE:")
print(invoice)

purchase_order = get_purchase_order("PO-1001")

print("\nPURCHASE ORDER:")
print(purchase_order)

goods_received = get_goods_received("PO-1001")

print("\nGOODS RECEIVED:")
print(goods_received)

duplicate_check = check_duplicate_invoice("INV-5003")

print("\nDUPLICATE CHECK:")
print(duplicate_check)

analysis = analyze_invoice("INV-5001")

print("\nINVOICE ANALYSIS:")
print(analysis)


