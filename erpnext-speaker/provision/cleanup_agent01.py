import frappe
import os

SITES_PATH = "/home/frappe/frappe-bench/sites"
os.chdir(SITES_PATH)
frappe.init(site="Mohspeaker.local", sites_path=SITES_PATH)
frappe.connect()

# Cancel and delete the linked Delivery Note
dn_name = "MAT-DN-2026-00001"
if frappe.db.exists("Delivery Note", dn_name):
    dn = frappe.get_doc("Delivery Note", dn_name)
    if dn.docstatus == 1:
        dn.cancel()
        print(f"Cancelled {dn_name}")
    frappe.delete_doc("Delivery Note", dn_name, force=True)
    print(f"Deleted {dn_name}")
else:
    print(f"{dn_name} not found")

# Now delete Agent-01 if you want
if frappe.db.exists("Customer", "Agent-01"):
    frappe.delete_doc("Customer", "Agent-01", force=True)
    print("Deleted Customer Agent-01")

# Also delete raminspeaker if it's unwanted
if frappe.db.exists("Customer", "raminspeaker"):
    frappe.delete_doc("Customer", "raminspeaker", force=True)
    print("Deleted Customer raminspeaker")

frappe.db.commit()
print("Cleanup complete.")
