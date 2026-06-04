"""
Moh Speaker — Add Stock Verification Test
=========================================
Checks or creates "Speaker Model X" item, adds 5 units at 1500 Birr to Finished Goods,
and prints the resulting stock balance.

Run inside the backend container:
  /home/frappe/frappe-bench/env/bin/python /home/frappe/provision/run_test.py
"""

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

def check_or_create_item():
    item_code = "Speaker Model X"
    if not frappe.db.exists("Item", item_code):
        print(f"Item '{item_code}' does not exist. Creating it...")
        # Get standard Item Group and UOM
        item_group = frappe.db.get_value("Item Group", {"is_group": 0}, "name") or "All Item Groups"
        uom = "Nos"
        if not frappe.db.exists("UOM", uom):
            uom_doc = frappe.get_doc({"doctype": "UOM", "uom_name": uom, "name": uom})
            uom_doc.insert(ignore_permissions=True)
            
        item = frappe.get_doc({
            "doctype": "Item",
            "item_code": item_code,
            "item_name": item_code,
            "item_group": item_group,
            "stock_uom": uom,
            "is_stock_item": 1,
            "opening_stock": 0
        })
        item.insert(ignore_permissions=True)
        print(f"Created Item: {item_code}")
    else:
        print(f"Item '{item_code}' already exists.")

def add_stock():
    # Find Finished Goods warehouse name
    fg_wh = frappe.db.get_value("Warehouse", {"warehouse_name": "Finished Goods", "company": "Moh Speaker"}, "name")
    if not fg_wh:
        fg_wh = "Finished Goods - MS"
        
    print(f"Target Warehouse: {fg_wh}")
    
    # Create Stock Entry
    se = frappe.get_doc({
        "doctype": "Stock Entry",
        "stock_entry_type": "Material Receipt",
        "purpose": "Material Receipt",
        "posting_date": frappe.utils.today(),
        "company": "Moh Speaker",
        "items": [
            {
                "item_code": "Speaker Model X",
                "qty": 5,
                "t_warehouse": fg_wh,
                "basic_rate": 1500
            }
        ]
    })
    se.insert(ignore_permissions=True)
    se.submit()
    print(f"Successfully created and submitted Stock Entry: {se.name}")

def verify_stock():
    fg_wh = frappe.db.get_value("Warehouse", {"warehouse_name": "Finished Goods", "company": "Moh Speaker"}, "name")
    if not fg_wh:
        fg_wh = "Finished Goods - MS"
        
    # Query bin
    bin_qty = frappe.db.get_value("Bin", {"item_code": "Speaker Model X", "warehouse": fg_wh}, "actual_qty")
    print(f"\nVerification:")
    print(f"Stock balance of 'Speaker Model X' in warehouse '{fg_wh}': {bin_qty} units")

if __name__ == "__main__":
    init_frappe()
    check_or_create_item()
    add_stock()
    frappe.db.commit()
    verify_stock()
