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
    print(f"Connected to site: {SITE_NAME}")

def main():
    init_frappe()
    
    workspace_name = "Buying"
    if not frappe.db.exists("Workspace", workspace_name):
        print(f"Workspace {workspace_name} not found!")
        return

    # Reload to start fresh from database
    ws = frappe.get_doc("Workspace", workspace_name)
    
    # Check if shortcut already exists in child table
    shortcut_exists = False
    for s in ws.shortcuts:
        if s.link_to == "Purchase Receipt" or s.label == "Purchase Receipt":
            shortcut_exists = True
            break
            
    if shortcut_exists:
        print("Shortcut already exists in shortcuts child table. Removing and recreating clean...")
        ws.shortcuts = [s for s in ws.shortcuts if s.link_to != "Purchase Receipt" and s.label != "Purchase Receipt"]

    # Generate a unique ID for the content item
    new_id = frappe.generate_hash(length=10)
    
    # Parse the content
    try:
        content = json.loads(ws.content) if ws.content else []
    except Exception as e:
        content = []

    # Clean up any old Purchase Receipt entry from content
    content = [item for item in content if not (item.get("type") == "shortcut" and item.get("data", {}).get("shortcut_name") == "Purchase Receipt")]

    # Find the index of Purchase Order to place it next to it
    po_index = -1
    for idx, item in enumerate(content):
        if item.get("type") == "shortcut" and item.get("data", {}).get("shortcut_name") == "Purchase Order":
            po_index = idx
            break

    pr_shortcut_content = {
        "id": new_id,
        "type": "shortcut",
        "data": {
            "shortcut_name": "Purchase Receipt",
            "shortcut_type": "DocType",
            "link_to": "Purchase Receipt",
            "label": "Purchase Receipt",
            "color": "#F39C12",
            "icon": "receive",
            "col": 3
        }
    }

    if po_index != -1:
        content.insert(po_index + 1, pr_shortcut_content)
    else:
        content.append(pr_shortcut_content)

    ws.content = json.dumps(content)

    # Add to the shortcuts child table as well
    ws.append("shortcuts", {
        "label": "Purchase Receipt",
        "link_to": "Purchase Receipt",
        "type": "DocType",
        "icon": "receive",
        "color": "#F39C12",
        "idx": len(ws.shortcuts) + 1
    })

    # Save
    ws.save(ignore_permissions=True)
    frappe.db.commit()
    frappe.clear_cache()
    print("Successfully updated content JSON and shortcuts child table!")

if __name__ == "__main__":
    main()
