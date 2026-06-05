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
        print(f"Linked Stock Entry {se_name} to Work Order {wo_name}")

    # 2. Update Work Order parent status directly in the database to bypass validation
    if frappe.db.exists("Work Order", wo_name):
        frappe.db.set_value("Work Order", wo_name, "status", "In Process")
        print(f"Updated Work Order {wo_name} status to 'In Process' in DB.")
        
        # 3. Update the transferred_qty for each child row in required_items (Work Order Item)
        # Find the correct child table name. Let's query child items.
        child_items = frappe.get_all("Work Order Item", filters={"parent": wo_name}, fields=["name"])
        for item in child_items:
            frappe.db.set_value("Work Order Item", item.name, "transferred_qty", 5.0)
            print(f"Updated Work Order Item {item.name} transferred_qty to 5.0")
            
    frappe.db.commit()
    frappe.clear_cache()
    print("Database committed and cache cleared successfully!")

if __name__ == "__main__":
    main()
