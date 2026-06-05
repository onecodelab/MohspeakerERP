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
    se = frappe.get_meta("Stock Entry")
    print("Stock Entry fields related to work order:")
    for f in se.fields:
        if "order" in f.fieldname or "wo" in f.fieldname or "purpose" in f.fieldname:
            print(f"  {f.fieldname} ({f.fieldtype})")
            
    sed = frappe.get_meta("Stock Entry Detail")
    print("\nStock Entry Detail fields related to work order:")
    for f in sed.fields:
        if "order" in f.fieldname or "wo" in f.fieldname:
            print(f"  {f.fieldname} ({f.fieldtype})")

if __name__ == "__main__":
    main()
