"""
Moh Speaker — Provision Stock Button Customization
==================================================
Creates custom client scripts for Stock Entry and BOM doctypes,
and adds the "አክል ክምችት (Add Stock)" Quick Access button to the Home workspace.

Run inside the backend container:
  /home/frappe/frappe-bench/env/bin/python /home/frappe/provision/provision_stock_button.py
"""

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

def create_client_scripts():
    print("Creating Client Scripts...")
    
    # 1. Stock Entry Client Script (Form view)
    se_script_name = frappe.db.get_value("Client Script", {"dt": "Stock Entry", "enabled": 1}, "name")
    se_script_content = """
frappe.ui.form.on('Stock Entry', {
    refresh: function(frm) {
        frm.add_custom_button(__('አክል ክምችት (Add Stock)'), function() {
            frappe.ui.toolbar.show_add_stock_dialog();
        });
    }
});
"""
    if se_script_name:
        se_doc = frappe.get_doc("Client Script", se_script_name)
        se_doc.script = se_script_content
        se_doc.save(ignore_permissions=True)
        print("Updated Stock Entry Client Script")
    else:
        se_doc = frappe.get_doc({
            "doctype": "Client Script",
            "name": "Stock Entry Customization",
            "dt": "Stock Entry",
            "view": "Form",
            "enabled": 1,
            "script": se_script_content
        })
        se_doc.insert(ignore_permissions=True)
        print("Created Stock Entry Client Script")

    # 2. BOM Client Script (List view)
    bom_script_name = frappe.db.get_value("Client Script", {"dt": "BOM", "enabled": 1}, "name")
    bom_script_content = """
frappe.listview_settings['BOM'] = {
    refresh: function(listview) {
        listview.page.add_inner_button(__('አክል ክምችት (Add Stock)'), function() {
            frappe.ui.toolbar.show_add_stock_dialog();
        });
    }
};
"""
    if bom_script_name:
        bom_doc = frappe.get_doc("Client Script", bom_script_name)
        bom_doc.script = bom_script_content
        bom_doc.save(ignore_permissions=True)
        print("Updated BOM Client Script")
    else:
        bom_doc = frappe.get_doc({
            "doctype": "Client Script",
            "name": "BOM Customization",
            "dt": "BOM",
            "view": "List",
            "enabled": 1,
            "script": bom_script_content
        })
        bom_doc.insert(ignore_permissions=True)
        print("Created BOM Client Script")

def add_quick_access_button():
    print("Adding Quick Access Button to Home Workspace...")
    
    home_ws = None
    for ws_name in ["Home", "home"]:
        if frappe.db.exists("Workspace", ws_name):
            home_ws = frappe.get_doc("Workspace", ws_name)
            break
            
    if not home_ws:
        print("Error: Home workspace not found.")
        return
        
    content = json.loads(home_ws.content)
    
    # Check if the "አክል ክምችት (Add Stock)" shortcut is already in content
    exists = False
    for item in content:
        if item.get("type") == "shortcut" and item.get("data", {}).get("shortcut_name") == "አክል ክምችት (Add Stock)":
            exists = True
            break
            
    if not exists:
        # Add the new shortcut to the content JSON
        new_shortcut = {
            "type": "shortcut",
            "data": {
                "shortcut_name": "አክል ክምችት (Add Stock)",
                "shortcut_type": "URL",
                "url": "javascript:frappe.ui.toolbar.show_add_stock_dialog()",
                "label": "አክል ክምችት (Add Stock)",
                "color": "#10B981", # Emerald green
                "icon": "add"
            }
        }
        # Insert the new shortcut right after the spacer/header (at index 2)
        content.insert(2, new_shortcut)
        home_ws.content = json.dumps(content)
        home_ws.save(ignore_permissions=True)
        print("Successfully added Quick Access Button to Home Workspace")
    else:
        print("Quick Access Button already exists in Home Workspace")

if __name__ == "__main__":
    init_frappe()
    create_client_scripts()
    add_quick_access_button()
    frappe.db.commit()
    frappe.clear_cache()
    print("All db updates complete!")
