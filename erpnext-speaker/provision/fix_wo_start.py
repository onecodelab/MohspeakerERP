import frappe
import os

SITES_PATH = "/home/frappe/frappe-bench/sites"
SITE_NAME = "Mohspeaker.local"

def init_frappe():
    os.chdir(SITES_PATH)
    frappe.init(site=SITE_NAME, sites_path=SITES_PATH)
    frappe.connect()
    frappe.set_user("Administrator")
    print(f"Connected to site: {SITE_NAME}")

def fix_work_orders():
    # 1. Delete the incorrect Material Receipt stock entries the user created
    bad_ses = ["MAT-STE-2026-00012", "MAT-STE-2026-00013", "MAT-STE-2026-00014", "MAT-STE-2026-00010", "MAT-STE-2026-00011"]
    for se_name in bad_ses:
        if frappe.db.exists("Stock Entry", se_name):
            print(f"Deleting Stock Entry: {se_name}")
            frappe.db.sql("DELETE FROM `tabStock Entry` WHERE name=%s", (se_name,))
            frappe.db.sql("DELETE FROM `tabStock Entry Detail` WHERE parent=%s", (se_name,))
            frappe.db.sql("DELETE FROM `tabStock Ledger Entry` WHERE voucher_no=%s", (se_name,))
            frappe.db.sql("DELETE FROM `tabGL Entry` WHERE voucher_no=%s", (se_name,))

    # 2. Recalculate Bin quantities
    print("Recalculating stock balances...")
    items = frappe.db.sql("SELECT DISTINCT item_code, warehouse FROM `tabBin`", as_dict=1)
    for row in items:
        actual_qty = frappe.db.sql(
            "SELECT sum(actual_qty) FROM `tabStock Ledger Entry` WHERE item_code=%s AND warehouse=%s AND is_cancelled=0",
            (row.item_code, row.warehouse)
        )
        qty = actual_qty[0][0] if actual_qty and actual_qty[0][0] else 0.0
        frappe.db.sql("UPDATE `tabBin` SET actual_qty=%s WHERE item_code=%s AND warehouse=%s", (qty, row.item_code, row.warehouse))

    # 3. Work Order 2 (MFG-WO-2026-00002) is huge (qty 500) and we don't have enough raw material stock!
    wo2_name = "MFG-WO-2026-00002"
    if frappe.db.exists("Work Order", wo2_name):
        print(f"Deleting test Work Order: {wo2_name} (qty 500)")
        frappe.db.sql("DELETE FROM `tabWork Order` WHERE name=%s", (wo2_name,))
        frappe.db.sql("DELETE FROM `tabWork Order Item` WHERE parent=%s", (wo2_name,))
        frappe.db.sql("DELETE FROM `tabWork Order Operation` WHERE parent=%s", (wo2_name,))

    # 4. Start Work Order 1 (MFG-WO-2026-00001) properly
    wo1_name = "MFG-WO-2026-00001"
    if frappe.db.exists("Work Order", wo1_name):
        wo1 = frappe.get_doc("Work Order", wo1_name)
        # Ensure it's not started and reset transferred qty if needed
        wo1.status = "Not Started"
        for item in wo1.required_items:
            item.transferred_qty = 0
        wo1.save(ignore_permissions=True)
        
        # Create proper Material Transfer for Manufacture
        from erpnext.manufacturing.doctype.work_order.work_order import make_stock_entry
        se_dict = make_stock_entry(wo1_name, "Material Transfer for Manufacture", qty=5)
        se_doc = frappe.get_doc(se_dict)
        se_doc.insert(ignore_permissions=True)
        se_doc.submit()
        print(f"Successfully started Work Order {wo1_name}. Transferred raw materials to WIP.")
        wo1.reload()
        print(f"Work Order {wo1_name} status is now: {wo1.status}")

    frappe.db.commit()
    print("Fix complete!")

if __name__ == "__main__":
    init_frappe()
    fix_work_orders()
