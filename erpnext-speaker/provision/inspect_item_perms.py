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
    print("User roles for Administrator:")
    user = frappe.get_doc("User", "Administrator")
    for r in user.roles:
        print(f"  Role: {r.role}")
        
    print("\nCustom DocPerms for Item:")
    perms = frappe.get_all("Custom DocPerm", filters={"parent": "Item"}, fields=["role", "read", "write", "create", "delete"])
    for p in perms:
        print(f"  Role: {p.role}, Read: {p.read}, Write: {p.write}, Create: {p.create}, Delete: {p.delete}")

    print("\nStandard DocPerms for Item:")
    meta = frappe.get_meta("Item")
    for p in meta.permissions:
        print(f"  Role: {p.role}, Read: {p.read}, Write: {p.write}, Create: {p.create}, Delete: {p.delete}")

if __name__ == "__main__":
    main()
