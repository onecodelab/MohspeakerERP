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

def add_system_manager_perm(doctype):
    # Check if a custom permission already exists for System Manager on this doctype
    exists = frappe.db.exists("Custom DocPerm", {"parent": doctype, "role": "System Manager"})
    
    # Check if the doctype is submittable
    meta = frappe.get_meta(doctype)
    is_submittable = meta.is_submittable

    perm_dict = {
        "doctype": "Custom DocPerm",
        "parent": doctype,
        "parenttype": "DocType",
        "parentfield": "permissions",
        "role": "System Manager",
        "permlevel": 0,
        "read": 1,
        "write": 1,
        "create": 1,
        "delete": 1,
        "submit": 1 if is_submittable else 0,
        "cancel": 1 if is_submittable else 0,
        "amend": 1 if is_submittable else 0,
        "print": 1,
        "email": 1,
        "export": 1,
        "import": 1,
        "report": 1,
        "share": 1
    }

    if exists:
        print(f"System Manager custom permission already exists for {doctype}. Updating permissions to full access...")
        doc = frappe.get_doc("Custom DocPerm", exists)
        for key, val in perm_dict.items():
            if key not in ["doctype", "parent", "parenttype", "parentfield", "role"]:
                setattr(doc, key, val)
        doc.save(ignore_permissions=True)
    else:
        print(f"Creating full System Manager custom permission for {doctype}...")
        doc = frappe.get_doc(perm_dict)
        doc.insert(ignore_permissions=True)

def main():
    init_frappe()
    
    # Doctypes that had custom permissions added for Counter Staff
    doctypes_to_fix = ["Item", "Stock Entry", "Warehouse", "Customer", "Delivery Note"]
    
    for dt in doctypes_to_fix:
        add_system_manager_perm(dt)
        
    frappe.db.commit()
    frappe.clear_cache()
    print("Permissions restored and site cache cleared.")

if __name__ == "__main__":
    main()
