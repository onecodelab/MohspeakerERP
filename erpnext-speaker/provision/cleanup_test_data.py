"""
Moh Speaker — Cleanup Test/Dummy Data
======================================
Deletes all test Stock Entries, their Stock Ledger Entries,
GL Entries, and custom Stock Entry Types.

Run inside the backend container:
  /home/frappe/frappe-bench/env/bin/python /home/frappe/provision/cleanup_test_data.py
"""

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

def list_stock_entries():
    """List all existing Stock Entries."""
    entries = frappe.get_all("Stock Entry",
        fields=["name", "stock_entry_type", "posting_date", "docstatus"],
        order_by="name"
    )
    print(f"\nFound {len(entries)} Stock Entries:")
    for e in entries:
        status = {0: "Draft", 1: "Submitted", 2: "Cancelled"}.get(e.docstatus, "Unknown")
        print(f"  {e.name} | type={e.stock_entry_type} | date={e.posting_date} | status={status}")
    return entries

def list_stock_entry_types():
    """List all Stock Entry Types."""
    types = frappe.get_all("Stock Entry Type", pluck="name")
    print(f"\nFound {len(types)} Stock Entry Types:")
    for t in types:
        print(f"  {t}")
    return types

def delete_all_stock_entries(entries):
    """Delete all Stock Entries and their related ledger entries."""
    for e in entries:
        name = e.name
        print(f"\n  Deleting Stock Entry: {name} (docstatus={e.docstatus})...")

        # Cancel submitted entries first
        if e.docstatus == 1:
            try:
                doc = frappe.get_doc("Stock Entry", name)
                doc.flags.ignore_permissions = True
                doc.cancel()
                print(f"    Cancelled {name}")
            except Exception as ex:
                print(f"    Warning: Could not cancel {name}: {ex}")
                # Force cancel via DB
                frappe.db.set_value("Stock Entry", name, "docstatus", 2)

        # Delete child items
        frappe.db.delete("Stock Entry Detail", {"parent": name})

        # Delete related ledger entries
        frappe.db.delete("Stock Ledger Entry", {"voucher_no": name})
        frappe.db.delete("GL Entry", {"voucher_no": name})

        # Delete the Stock Entry itself
        frappe.db.delete("Stock Entry", {"name": name})
        print(f"    Deleted {name} and all related records")

    frappe.db.commit()
    print(f"\n  Successfully deleted {len(entries)} Stock Entries")

def delete_custom_stock_entry_types():
    """Delete custom/test Stock Entry Types."""
    custom_types_to_delete = [
        "box assmbly",
        "full matrial of speakeker model x",
        "speaker model x",
    ]

    # Also find any non-standard types
    standard_types = {
        "Material Issue", "Material Receipt", "Material Transfer",
        "Material Transfer for Manufacture", "Manufacture",
        "Repack", "Send to Subcontractor", "Material Consumption for Manufacture",
        "Send to Warehouse", "Receive at Warehouse"
    }

    all_types = frappe.get_all("Stock Entry Type", pluck="name")
    for t in all_types:
        if t in standard_types:
            continue
        if t.lower() in [ct.lower() for ct in custom_types_to_delete] or t not in standard_types:
            # Check if it's actually custom (not standard)
            if t not in standard_types:
                custom_types_to_delete.append(t)

    # Deduplicate
    seen = set()
    unique_types = []
    for t in custom_types_to_delete:
        if t.lower() not in seen:
            seen.add(t.lower())
            unique_types.append(t)

    deleted_count = 0
    for type_name in unique_types:
        if frappe.db.exists("Stock Entry Type", type_name):
            frappe.delete_doc("Stock Entry Type", type_name, force=True, ignore_permissions=True)
            print(f"  Deleted Stock Entry Type: {type_name}")
            deleted_count += 1
        else:
            print(f"  Stock Entry Type not found (skipping): {type_name}")

    frappe.db.commit()
    print(f"\n  Deleted {deleted_count} custom Stock Entry Types")

def recalculate_stock():
    """Recalculate stock balances after deleting entries."""
    print("\n  Recalculating stock balances...")
    # Clear Bin table for recalculation
    bins = frappe.get_all("Bin", fields=["name", "item_code", "warehouse"])
    for b in bins:
        sle_qty = frappe.db.sql(
            """SELECT SUM(actual_qty) FROM `tabStock Ledger Entry`
               WHERE item_code=%s AND warehouse=%s AND is_cancelled=0""",
            (b.item_code, b.warehouse)
        )
        actual = sle_qty[0][0] if sle_qty and sle_qty[0][0] else 0
        frappe.db.set_value("Bin", b.name, "actual_qty", actual)
    frappe.db.commit()
    print("  Stock balances recalculated")

if __name__ == "__main__":
    init_frappe()

    print("\n" + "=" * 60)
    print("STEP 1: List all Stock Entries")
    print("=" * 60)
    entries = list_stock_entries()

    print("\n" + "=" * 60)
    print("STEP 2: List all Stock Entry Types")
    print("=" * 60)
    types = list_stock_entry_types()

    print("\n" + "=" * 60)
    print("STEP 3: Delete all Stock Entries and related records")
    print("=" * 60)
    if entries:
        delete_all_stock_entries(entries)
    else:
        print("  No Stock Entries to delete")

    print("\n" + "=" * 60)
    print("STEP 4: Delete custom Stock Entry Types")
    print("=" * 60)
    delete_custom_stock_entry_types()

    print("\n" + "=" * 60)
    print("STEP 5: Recalculate stock balances")
    print("=" * 60)
    recalculate_stock()

    frappe.clear_cache()
    print("\n" + "=" * 60)
    print("CLEANUP COMPLETE!")
    print("=" * 60)
