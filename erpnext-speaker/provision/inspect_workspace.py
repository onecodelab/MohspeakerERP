import frappe
import json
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
    ws = frappe.get_doc("Workspace", "Buying")
    print("Workspace fields:")
    for field in ["name", "title", "icon", "is_standard", "public", "content"]:
        print(f"  {field}: {getattr(ws, field, None)}")
    
    print("\nShortcuts:")
    if hasattr(ws, "shortcuts"):
        for s in ws.shortcuts:
            print(f"  label: {s.label}, link_to: {s.link_to}, type: {s.type}")
    else:
        print("  No shortcuts attribute found!")

if __name__ == "__main__":
    main()
