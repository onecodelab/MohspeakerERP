import frappe
import os

SITES_PATH = "/home/frappe/frappe-bench/sites"
SITE_NAME = "Mohspeaker.local"

def init_frappe():
    os.chdir(SITES_PATH)
    frappe.init(site=SITE_NAME, sites_path=SITES_PATH)
    frappe.connect()
    frappe.set_user("Administrator")

def main():
    init_frappe()
    # List bins for Speaker Driver Frame
    bins = frappe.get_all("Bin", filters={"item_code": "Speaker Driver Frame"}, fields=["warehouse", "actual_qty", "ordered_qty", "reserved_qty_for_production"])
    print("Bins for Speaker Driver Frame:")
    for b in bins:
        print(f"  Warehouse: {b.warehouse}, Actual Qty: {b.actual_qty}, Ordered: {b.ordered_qty}, Reserved: {b.reserved_qty_for_production}")
        
    print("\nBins for MDF Panel Set:")
    bins_mdf = frappe.get_all("Bin", filters={"item_code": "MDF Panel Set"}, fields=["warehouse", "actual_qty", "ordered_qty", "reserved_qty_for_production"])
    for b in bins_mdf:
        print(f"  Warehouse: {b.warehouse}, Actual Qty: {b.actual_qty}, Ordered: {b.ordered_qty}, Reserved: {b.reserved_qty_for_production}")

if __name__ == "__main__":
    main()
