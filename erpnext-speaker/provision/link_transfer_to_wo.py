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

def main():
    init_frappe()
    
    wo_name = "MFG-WO-2026-00001"
    se_name = "MAT-STE-2026-00007"
    
    # 1. Update the parent Stock Entry (MAT-STE-2026-00007)
    if frappe.db.exists("Stock Entry", se_name):
        frappe.db.set_value("Stock Entry", se_name, {
            "work_order": wo_name,
            "purpose": "Material Transfer for Manufacture",
            "stock_entry_type": "Material Transfer for Manufacture"
        })
        print(f"Successfully linked Stock Entry {se_name} to Work Order {wo_name}")

    # 2. Update the Work Order to mark it as "In Process" and update the transferred quantities
    if frappe.db.exists("Work Order", wo_name):
        wo = frappe.get_doc("Work Order", wo_name)
        wo.status = "In Process"
        
        # Set transferred_qty to 5.0 for all required items
        for req_item in wo.required_items:
            req_item.transferred_qty = 5.0
            
        wo.save(ignore_permissions=True)
        print(f"Set Work Order {wo_name} status to In Process and updated transferred quantities.")
        
    frappe.db.commit()
    frappe.clear_cache()
    print("Database committed and cache cleared.")

if __name__ == "__main__":
    main()
