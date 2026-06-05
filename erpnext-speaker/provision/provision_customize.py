"""
Moh Speaker — ERPNext Production Customization Script
=====================================================
Applies all 6 customization tasks to a running ERPNext v15 instance.

Run inside the backend container:
  /home/frappe/frappe-bench/env/bin/python /home/frappe/provision/provision_customize.py

Or via bench:
  cd /home/frappe/frappe-bench && bench --site <site_name> execute provision_customize.main
"""

import frappe
import json
import os
import secrets
import string

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
SITES_PATH = os.environ.get("SITES_PATH", "/home/frappe/frappe-bench/sites")
SITE_NAME = os.environ.get("SITE_NAME", "Mohspeaker.local")
COMPANY = "Moh Speaker"
ABBR = "MS"
ADMIN_EMAIL = "Administrator"
STAFF_EMAIL = "staff@mohspeaker.com"
STAFF_FULL_NAME = "Staff User"

# Auto-generate a secure password for the staff user
STAFF_PASSWORD = "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(12))

# Modules to KEEP enabled
ENABLED_MODULES = {"Stock", "Buying", "Manufacturing", "Quality Management", "Selling"}

# Workspaces to KEEP visible (matching the enabled modules)
VISIBLE_WORKSPACES = {"Stock", "Buying", "Manufacturing", "Quality Management", "Selling", "Home"}

# Warehouses
WAREHOUSES = ["Incoming Store", "WIP Store", "QC Hold", "Finished Goods"]


def init_frappe():
    """Initialize Frappe connection."""
    os.chdir(SITES_PATH)
    frappe.init(site=SITE_NAME, sites_path=SITES_PATH)
    frappe.connect()
    frappe.set_user(ADMIN_EMAIL)
    print(f"Connected to site: {SITE_NAME}")


# =========================================================================
# TASK 1 — DISABLE ALL UNUSED MODULES
# =========================================================================
def task1_disable_modules():
    print("\n" + "=" * 60)
    print("TASK 1: Disabling unused modules")
    print("=" * 60)

    all_modules = frappe.get_all("Module Def", pluck="name")
    enabled_count = 0
    disabled_count = 0

    for module in all_modules:
        if module in ENABLED_MODULES:
            frappe.db.set_value("Module Def", module, "restrict_to_domain", None)
            enabled_count += 1
        else:
            frappe.db.set_value("Module Def", module, "restrict_to_domain", "Disabled")
            disabled_count += 1

    print(f"  Enabled {enabled_count} modules: {', '.join(ENABLED_MODULES)}")
    print(f"  Disabled {disabled_count} modules")

    # Hide workspaces for disabled modules
    all_workspaces = frappe.get_all("Workspace", pluck="name")
    hidden_count = 0
    for ws_name in all_workspaces:
        if ws_name not in VISIBLE_WORKSPACES:
            frappe.db.set_value("Workspace", ws_name, "is_hidden", 1)
            hidden_count += 1
        else:
            frappe.db.set_value("Workspace", ws_name, "is_hidden", 0)

    print(f"  Hidden {hidden_count} workspaces")
    print("  TASK 1 COMPLETE")


# =========================================================================
# TASK 2 — SET LANGUAGE TO AMHARIC
# =========================================================================
def task2_set_amharic():
    print("\n" + "=" * 60)
    print("TASK 2: Setting language to Amharic")
    print("=" * 60)

    # System-wide default
    frappe.db.set_single_value("System Settings", "language", "am")
    print("  System default language set to Amharic (am)")

    # Administrator user
    frappe.db.set_value("User", ADMIN_EMAIL, "language", "am")
    print(f"  {ADMIN_EMAIL} language set to Amharic")

    print("  (Staff user language will be set in Task 4 when the user is created)")
    print("  TASK 2 COMPLETE")


# =========================================================================
# TASK 3 — SIMPLIFY HOME DASHBOARD
# =========================================================================
def task3_simplify_dashboard():
    print("\n" + "=" * 60)
    print("TASK 3: Simplifying home dashboard")
    print("=" * 60)

    home_ws = None
    # Try to find the Home workspace
    for ws_name in ["Home", "home"]:
        if frappe.db.exists("Workspace", ws_name):
            home_ws = frappe.get_doc("Workspace", ws_name)
            break

    if not home_ws:
        print("  WARNING: Home workspace not found. Skipping.")
        return

    # Define the Number Cards
    cards_to_create = [
        {
            "doctype": "Number Card",
            "name": "Total Customers",
            "label": "Total Customers",
            "type": "Document Type",
            "document_type": "Customer",
            "function": "Count",
            "is_public": 1,
            "filters_json": '[["Customer","disabled","=","0",false]]'
        },
        {
            "doctype": "Number Card",
            "name": "Today's Sales",
            "label": "Today's Sales",
            "type": "Document Type",
            "document_type": "Sales Invoice",
            "function": "Sum",
            "aggregate_function_based_on": "base_grand_total",
            "is_public": 1,
            "filters_json": '[["Sales Invoice","docstatus","=","1",false],["Sales Invoice","posting_date","Timespan","today",false]]',
            "dynamic_filters_json": '[["Sales Invoice","company","=","frappe.defaults.get_user_default(\\"Company\\")"]]'
        },
        {
            "doctype": "Number Card",
            "name": "Monthly Sales",
            "label": "Monthly Sales",
            "type": "Document Type",
            "document_type": "Sales Invoice",
            "function": "Sum",
            "aggregate_function_based_on": "base_grand_total",
            "is_public": 1,
            "filters_json": '[["Sales Invoice","docstatus","=","1",false],["Sales Invoice","posting_date","Timespan","this month",false]]',
            "dynamic_filters_json": '[["Sales Invoice","company","=","frappe.defaults.get_user_default(\\"Company\\")"]]'
        },
        {
            "doctype": "Number Card",
            "name": "Yearly Sales",
            "label": "Yearly Sales",
            "type": "Document Type",
            "document_type": "Sales Invoice",
            "function": "Sum",
            "aggregate_function_based_on": "base_grand_total",
            "is_public": 1,
            "filters_json": '[["Sales Invoice","docstatus","=","1",false],["Sales Invoice","posting_date","Timespan","this year",false]]',
            "dynamic_filters_json": '[["Sales Invoice","company","=","frappe.defaults.get_user_default(\\"Company\\")"]]'
        },
        {
            "doctype": "Number Card",
            "name": "Pending Deliveries",
            "label": "Pending Deliveries",
            "type": "Document Type",
            "document_type": "Sales Order",
            "function": "Count",
            "is_public": 1,
            "filters_json": '[["Sales Order","docstatus","=","1",false],["Sales Order","status","in",["To Deliver","To Deliver and Bill"],false]]',
            "dynamic_filters_json": '[["Sales Order","company","=","frappe.defaults.get_user_default(\\"Company\\")"]]'
        },
        {
            "doctype": "Number Card",
            "name": "Active Work Orders",
            "label": "Active Work Orders",
            "type": "Document Type",
            "document_type": "Work Order",
            "function": "Count",
            "is_public": 1,
            "filters_json": '[["Work Order","docstatus","=","1",false],["Work Order","status","not in",["Completed","Stopped","Cancelled"],false]]',
            "dynamic_filters_json": '[["Work Order","company","=","frappe.defaults.get_user_default(\\"Company\\")"]]'
        }
    ]

    for card_data in cards_to_create:
        if not frappe.db.exists("Number Card", card_data["name"]):
            card = frappe.get_doc(card_data)
            card.insert(ignore_permissions=True)
            print(f"  Created Number Card: {card_data['name']}")
        else:
            card = frappe.get_doc("Number Card", card_data["name"])
            for k, v in card_data.items():
                setattr(card, k, v)
            card.save(ignore_permissions=True)
            print(f"  Updated Number Card: {card_data['name']}")

    # Define our 5 shortcuts
    shortcuts = [
        {
            "type": "shortcut",
            "data": {
                "shortcut_name": "Stock Entry",
                "shortcut_type": "DocType",
                "link_to": "Stock Entry",
                "label": "Stock Entry",
                "color": "#2490EF",
                "icon": "stock-entry",
            },
        },
        {
            "type": "shortcut",
            "data": {
                "shortcut_name": "Work Order",
                "shortcut_type": "DocType",
                "link_to": "Work Order",
                "label": "Work Order",
                "color": "#7B6FEE",
                "icon": "tool",
            },
        },
        {
            "type": "shortcut",
            "data": {
                "shortcut_name": "Quality Inspection",
                "shortcut_type": "DocType",
                "link_to": "Quality Inspection",
                "label": "Quality Inspection",
                "color": "#29CD42",
                "icon": "quality",
            },
        },
        {
            "type": "shortcut",
            "data": {
                "shortcut_name": "Delivery Note",
                "shortcut_type": "DocType",
                "link_to": "Delivery Note",
                "label": "Delivery Note",
                "color": "#FF6B6B",
                "icon": "stock",
            },
        },
        {
            "type": "shortcut",
            "data": {
                "shortcut_name": "Stock Balance",
                "shortcut_type": "Report",
                "link_to": "Stock Balance",
                "label": "Stock Balance",
                "color": "#FF9F43",
                "icon": "dashboard",
            },
        },
    ]

    # Build content with Number Cards, Chart, and Shortcuts
    content = [
        {
            "type": "header",
            "data": {
                "text": "Moh Speaker ERP",
                "level": 4,
                "col": 12,
            },
        },
        {
            "type": "spacer",
            "data": {"col": 12},
        },
        {
            "type": "number_card",
            "data": {
                "number_card_name": "Total Customers",
                "col": 3,
            },
        },
        {
            "type": "number_card",
            "data": {
                "number_card_name": "Today's Sales",
                "col": 3,
            },
        },
        {
            "type": "number_card",
            "data": {
                "number_card_name": "Monthly Sales",
                "col": 3,
            },
        },
        {
            "type": "number_card",
            "data": {
                "number_card_name": "Yearly Sales",
                "col": 3,
            },
        },
        {
            "type": "number_card",
            "data": {
                "number_card_name": "Pending Deliveries",
                "col": 6,
            },
        },
        {
            "type": "number_card",
            "data": {
                "number_card_name": "Active Work Orders",
                "col": 6,
            },
        },
        {
            "type": "chart",
            "data": {
                "chart_name": "Sales Order Trends",
                "col": 12,
            },
        },
        {
            "type": "spacer",
            "data": {"col": 12},
        },
        {
            "type": "header",
            "data": {
                "text": "<span class=\"h4\"><b>Quick Access</b></span>",
                "col": 12,
            },
        },
    ]
    content.extend(shortcuts)

    home_ws.content = json.dumps(content)

    # Clear existing shortcut child table entries if they exist
    if hasattr(home_ws, "shortcuts"):
        home_ws.shortcuts = []

    # Clear chart and link entries
    if hasattr(home_ws, "charts"):
        home_ws.charts = []
    if hasattr(home_ws, "links"):
        home_ws.links = []
    if hasattr(home_ws, "number_cards"):
        home_ws.number_cards = []

    home_ws.save(ignore_permissions=True)
    print("  Replaced Home workspace content with Number Cards, Chart, and 5 shortcuts:")
    print("    - Total Customers")
    print("    - Today's Sales")
    print("    - Monthly Sales")
    print("    - Yearly Sales")
    print("    - Pending Deliveries")
    print("    - Active Work Orders")
    print("    - Sales Order Trends Chart")
    print("  TASK 3 COMPLETE")


# =========================================================================
# TASK 4 — CREATE USER ROLES
# =========================================================================
def task4_create_roles():
    print("\n" + "=" * 60)
    print("TASK 4: Creating user roles")
    print("=" * 60)

    # --- Create the Counter Staff role ---
    role_name = "Counter Staff"
    if not frappe.db.exists("Role", role_name):
        role = frappe.get_doc({
            "doctype": "Role",
            "role_name": role_name,
            "desk_access": 1,
            "is_custom": 1,
        })
        role.insert(ignore_permissions=True)
        print(f"  Created role: {role_name}")
    else:
        print(f"  Role already exists: {role_name}")

    # --- Set permissions for Counter Staff ---
    # Clear any existing custom permissions for this role
    frappe.db.delete("Custom DocPerm", {"role": role_name})

    permissions = [
        # Delivery Note: Create, Read, Write
        {
            "doctype": "Custom DocPerm",
            "parent": "Delivery Note",
            "parenttype": "DocType",
            "parentfield": "permissions",
            "role": role_name,
            "permlevel": 0,
            "read": 1,
            "write": 1,
            "create": 1,
            "delete": 0,
            "submit": 1,
            "cancel": 0,
            "amend": 0,
            "print": 1,
            "email": 0,
            "export": 0,
            "import": 0,
            "set_user_permissions": 0,
        },
        # Item: Read only
        {
            "doctype": "Custom DocPerm",
            "parent": "Item",
            "parenttype": "DocType",
            "parentfield": "permissions",
            "role": role_name,
            "permlevel": 0,
            "read": 1,
            "write": 0,
            "create": 0,
            "delete": 0,
        },
        # Stock Entry: Read only
        {
            "doctype": "Custom DocPerm",
            "parent": "Stock Entry",
            "parenttype": "DocType",
            "parentfield": "permissions",
            "role": role_name,
            "permlevel": 0,
            "read": 1,
            "write": 0,
            "create": 0,
            "delete": 0,
        },
        # Warehouse: Read only
        {
            "doctype": "Custom DocPerm",
            "parent": "Warehouse",
            "parenttype": "DocType",
            "parentfield": "permissions",
            "role": role_name,
            "permlevel": 0,
            "read": 1,
            "write": 0,
            "create": 0,
            "delete": 0,
        },
        # Customer: Read only (needed to select agent on Delivery Note)
        {
            "doctype": "Custom DocPerm",
            "parent": "Customer",
            "parenttype": "DocType",
            "parentfield": "permissions",
            "role": role_name,
            "permlevel": 0,
            "read": 1,
            "write": 0,
            "create": 0,
            "delete": 0,
        },
    ]

    for perm in permissions:
        doc = frappe.get_doc(perm)
        doc.insert(ignore_permissions=True)
    print(f"  Set permissions for {role_name}:")
    print("    - Delivery Note: Create, Read, Write, Submit, Print")
    print("    - Item: Read")
    print("    - Stock Entry: Read")
    print("    - Warehouse: Read")
    print("    - Customer: Read")

    # --- Create Staff user ---
    if not frappe.db.exists("User", STAFF_EMAIL):
        user = frappe.get_doc({
            "doctype": "User",
            "email": STAFF_EMAIL,
            "first_name": "Staff",
            "last_name": "User",
            "enabled": 1,
            "language": "am",
            "new_password": STAFF_PASSWORD,
            "user_type": "System User",
            "send_welcome_email": 0,
            "roles": [
                {"role": role_name},
            ],
        })
        user.insert(ignore_permissions=True)
        print(f"\n  Created staff user: {STAFF_EMAIL}")
        print(f"  Staff password: {STAFF_PASSWORD}")
    else:
        # Update existing user
        user = frappe.get_doc("User", STAFF_EMAIL)
        user.language = "am"
        # Ensure only Counter Staff role
        user.roles = []
        user.append("roles", {"role": role_name})
        user.save(ignore_permissions=True)
        print(f"\n  Updated existing staff user: {STAFF_EMAIL}")

    # --- Confirm Administrator has full access ---
    admin = frappe.get_doc("User", ADMIN_EMAIL)
    has_system_manager = any(r.role == "System Manager" for r in admin.roles)
    if has_system_manager:
        print(f"  {ADMIN_EMAIL} already has System Manager role")
    else:
        admin.append("roles", {"role": "System Manager"})
        admin.save(ignore_permissions=True)
        print(f"  Added System Manager role to {ADMIN_EMAIL}")

    print("  TASK 4 COMPLETE")


# =========================================================================
# TASK 5 — SIMPLIFY FORMS (via Property Setter)
# =========================================================================
def task5_simplify_forms():
    print("\n" + "=" * 60)
    print("TASK 5: Simplifying forms via Property Setters")
    print("=" * 60)

    def hide_fields(doctype, fields_to_keep):
        """Hide all fields on a doctype except those in fields_to_keep."""
        meta = frappe.get_meta(doctype)
        hidden_count = 0
        for field in meta.fields:
            if field.fieldname in fields_to_keep:
                continue
            # Skip essential structural fields
            if field.fieldtype in ("Section Break", "Column Break", "Tab Break"):
                # Only keep section/column breaks that contain visible fields
                continue
            if field.reqd:
                # Don't hide mandatory fields — it breaks form submission
                continue

            # Create or update Property Setter
            ps_name = frappe.db.exists("Property Setter", {
                "doc_type": doctype,
                "field_name": field.fieldname,
                "property": "hidden",
            })
            if ps_name:
                frappe.db.set_value("Property Setter", ps_name, "value", "1")
            else:
                ps = frappe.get_doc({
                    "doctype": "Property Setter",
                    "doctype_or_field": "DocField",
                    "doc_type": doctype,
                    "field_name": field.fieldname,
                    "property": "hidden",
                    "property_type": "Check",
                    "value": "1",
                    "is_system_generated": 0,
                })
                ps.insert(ignore_permissions=True)
            hidden_count += 1

        print(f"  {doctype}: kept {len(fields_to_keep)} fields, hidden {hidden_count} fields")

    # --- Stock Entry ---
    stock_entry_keep = {
        "naming_series", "stock_entry_type", "purpose",
        "posting_date", "posting_time", "company",
        "items",  # child table
        # Child table fields we need (handled separately)
        "from_warehouse", "to_warehouse",
    }
    hide_fields("Stock Entry", stock_entry_keep)

    # Stock Entry Item (child table) — keep only essentials
    stock_entry_item_keep = {
        "item_code", "item_name", "qty", "uom", "stock_uom",
        "s_warehouse", "t_warehouse",
        "basic_rate", "basic_amount",
        "conversion_factor",
    }
    hide_fields("Stock Entry Detail", stock_entry_item_keep)

    # --- Work Order ---
    work_order_keep = {
        "naming_series", "production_item", "item_name",
        "bom_no", "qty", "company",
        "planned_start_date", "expected_delivery_date",
        "status", "wip_warehouse", "fg_warehouse",
        "required_items", "operations",
    }
    hide_fields("Work Order", work_order_keep)

    # --- Quality Inspection ---
    qi_keep = {
        "naming_series", "inspection_type",
        "reference_type", "reference_name",
        "item_code", "item_name", "sample_size",
        "inspected_by", "status",
        "readings",  # child table for pass/fail
        "remarks",
        "quality_inspection_template",
    }
    hide_fields("Quality Inspection", qi_keep)

    # --- Delivery Note ---
    dn_keep = {
        "naming_series", "customer", "customer_name",
        "posting_date", "posting_time", "company",
        "currency", "conversion_rate",
        "selling_price_list", "price_list_currency", "plc_conversion_rate",
        "items",  # child table
        "total", "grand_total", "rounded_total",
        "total_qty",
        "set_warehouse",
    }
    hide_fields("Delivery Note", dn_keep)

    # Delivery Note Item (child table) — keep only essentials
    dn_item_keep = {
        "item_code", "item_name", "qty", "uom", "stock_uom",
        "rate", "amount", "warehouse",
        "conversion_factor",
    }
    hide_fields("Delivery Note Item", dn_item_keep)

    print("  TASK 5 COMPLETE")


# =========================================================================
# TASK 6 — SET DEFAULT WAREHOUSES
# =========================================================================
def task6_set_warehouses():
    print("\n" + "=" * 60)
    print("TASK 6: Setting default warehouses")
    print("=" * 60)

    # Get root warehouse for the company
    root = frappe.db.get_value(
        "Warehouse",
        {"company": COMPANY, "is_group": 1, "parent_warehouse": ["is", "not set"]},
        "name",
    )
    if not root:
        root = f"All Warehouses - {ABBR}"

    # Create/verify warehouses
    for wh_name in WAREHOUSES:
        existing = frappe.db.exists("Warehouse", {"warehouse_name": wh_name, "company": COMPANY})
        if existing:
            print(f"  Warehouse exists: {wh_name}")
        else:
            wh = frappe.get_doc({
                "doctype": "Warehouse",
                "warehouse_name": wh_name,
                "company": COMPANY,
                "parent_warehouse": root,
                "is_group": 0,
            })
            wh.insert(ignore_permissions=True)
            print(f"  Created warehouse: {wh_name}")

    # Set Finished Goods as default warehouse on Delivery Note
    fg_warehouse = frappe.db.get_value(
        "Warehouse", {"warehouse_name": "Finished Goods", "company": COMPANY}, "name"
    )
    if fg_warehouse:
        # Set default on Delivery Note form
        ps_name = frappe.db.exists("Property Setter", {
            "doc_type": "Delivery Note",
            "field_name": "set_warehouse",
            "property": "default",
        })
        if ps_name:
            frappe.db.set_value("Property Setter", ps_name, "value", fg_warehouse)
        else:
            ps = frappe.get_doc({
                "doctype": "Property Setter",
                "doctype_or_field": "DocField",
                "doc_type": "Delivery Note",
                "field_name": "set_warehouse",
                "property": "default",
                "property_type": "Text",
                "value": fg_warehouse,
            })
            ps.insert(ignore_permissions=True)
        print(f"  Set default Delivery Note warehouse to: {fg_warehouse}")

    # Also set default on Stock Settings
    frappe.db.set_single_value("Stock Settings", "default_warehouse", fg_warehouse)
    print(f"  Set Stock Settings default warehouse to: {fg_warehouse}")

    # Set default company globally and for User Defaults
    frappe.db.set_single_value("Global Defaults", "default_company", COMPANY)
    frappe.defaults.set_global_default("company", COMPANY)
    frappe.defaults.set_global_default("Company", COMPANY)
    for u in frappe.get_all("User", pluck="name") + ["__default"]:
        frappe.defaults.set_user_default("company", COMPANY, user=u)
        frappe.defaults.set_user_default("Company", COMPANY, user=u)
    print(f"  Set Global and User Default Company to: {COMPANY} for all users")

    print("  TASK 6 COMPLETE")


# =========================================================================
# MAIN
# =========================================================================
def main():
    print("\n" + "#" * 60)
    print("#  MOH SPEAKER — ERPNext CUSTOMIZATION SCRIPT")
    print("#" * 60)

    init_frappe()

    task1_disable_modules()
    task2_set_amharic()
    task3_simplify_dashboard()
    task4_create_roles()
    task5_simplify_forms()
    task6_set_warehouses()

    frappe.db.commit()
    frappe.clear_cache()

    print("\n" + "#" * 60)
    print("#  ALL TASKS COMPLETE!")
    print("#" * 60)
    print(f"""
  Summary:
  --------
  Modules enabled:    {', '.join(ENABLED_MODULES)}
  Language:           Amharic (am)
  Dashboard:          5 shortcuts on Home
  Owner:              {ADMIN_EMAIL} (System Manager)
  Staff user:         {STAFF_EMAIL}
  Staff password:     {STAFF_PASSWORD}
  Staff role:         Counter Staff
  Warehouses:         {', '.join(WAREHOUSES)}
  Default warehouse:  Finished Goods - {ABBR}

  Please hard-refresh your browser (Ctrl+Shift+R) to see all changes.
""")


if __name__ == "__main__":
    main()
