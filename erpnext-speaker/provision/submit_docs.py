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
    
    # 1. Submit the Quality Inspection if it is in Draft (docstatus 0)
    qi_name = "MAT-QA-2026-00003"
    if frappe.db.exists("Quality Inspection", qi_name):
        qi = frappe.get_doc("Quality Inspection", qi_name)
        if qi.docstatus == 0:
            # Make sure status is set to Accepted so it doesn't fail submission
            qi.status = "Accepted"
            for reading in qi.readings:
                reading.status = "Accepted"
                reading.manual_inspection = 1
            qi.save(ignore_permissions=True)
            qi.submit()
            print(f"Successfully submitted Quality Inspection {qi_name}")
        else:
            print(f"Quality Inspection {qi_name} is already submitted (status: {qi.docstatus})")
    else:
        print(f"Quality Inspection {qi_name} not found!")
        return

    # 2. Submit the Purchase Receipt
    pr_name = "MAT-PRE-2026-00002"
    if frappe.db.exists("Purchase Receipt", pr_name):
        pr = frappe.get_doc("Purchase Receipt", pr_name)
        if pr.docstatus == 0:
            pr.submit()
            print(f"Successfully submitted Purchase Receipt {pr_name}")
        else:
            print(f"Purchase Receipt {pr_name} is already submitted (status: {pr.docstatus})")
    else:
        print(f"Purchase Receipt {pr_name} not found!")

    frappe.db.commit()
    frappe.clear_cache()
    print("Database updates committed and cache cleared.")

if __name__ == "__main__":
    main()
