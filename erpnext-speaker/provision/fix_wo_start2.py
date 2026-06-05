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
    wo1_name = "MFG-WO-2026-00001"
    if frappe.db.exists("Work Order", wo1_name):
        wo1 = frappe.get_doc("Work Order", wo1_name)
        
        # 1. Set source warehouse! This is why it failed before.
        wo1.source_warehouse = "Incoming Store - MS"
        
        # Set transferred_qty to 0
        for item in wo1.required_items:
            item.transferred_qty = 0
            # Also set source_warehouse on the items
            item.source_warehouse = "Incoming Store - MS"
            
        wo1.save(ignore_permissions=True)
        
        # 2. Create proper Material Transfer for Manufacture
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
