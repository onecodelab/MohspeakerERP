import frappe
import os
from datetime import date
from frappe.utils import nowdate

SITES_PATH = "/home/frappe/frappe-bench/sites"

os.chdir(SITES_PATH)
frappe.init(site="Mohspeaker.local", sites_path=SITES_PATH)
frappe.connect()

COMPANY = "Moh Speaker"
ABBR = "MS"
ADMIN_EMAIL = "Administrator"


def ensure_doc(doctype, filters, values=None, submit=False):
    values = values or {}
    name = frappe.db.exists(doctype, filters)
    if name:
        doc = frappe.get_doc(doctype, name)
        changed = False
        for key, value in values.items():
            if key == "name":
                continue
            if hasattr(doc, key) and doc.get(key) != value:
                doc.set(key, value)
                changed = True
        if changed and doc.docstatus == 0:
            doc.save(ignore_permissions=True)
        return doc

    doc = frappe.get_doc({"doctype": doctype, **values})
    doc.insert(ignore_permissions=True)
    if submit and doc.meta.is_submittable:
        doc.submit()
    return doc


def get_default_account(account_type):
    return frappe.db.get_value(
        "Account",
        {"company": COMPANY, "account_type": account_type, "is_group": 0},
        "name",
    )


def setup_required_defaults():
    frappe.db.set_single_value("Global Defaults", "default_currency", "ETB")
    ensure_doc(
        "Address Template",
        {"country": "Ethiopia"},
        {
            "country": "Ethiopia",
            "is_default": 1,
            "template": "{{ address_line1 }}{% if address_line2 %}<br>{{ address_line2 }}{% endif %}<br>{{ city }}{% if state %}, {{ state }}{% endif %}{% if pincode %} {{ pincode }}{% endif %}<br>{{ country }}",
        },
    )
    ensure_doc(
        "Warehouse Type",
        {"name": "Transit"},
        {"name": "Transit", "warehouse_type": "Transit"},
    )
    ensure_doc(
        "Item Group",
        {"item_group_name": "All Item Groups"},
        {"item_group_name": "All Item Groups", "is_group": 1},
    )
    ensure_doc(
        "Customer Group",
        {"customer_group_name": "All Customer Groups"},
        {"customer_group_name": "All Customer Groups", "is_group": 1},
    )
    ensure_doc(
        "Customer Group",
        {"customer_group_name": "Agents"},
        {
            "customer_group_name": "Agents",
            "parent_customer_group": "All Customer Groups",
            "is_group": 0,
        },
    )
    ensure_doc(
        "Territory",
        {"territory_name": "All Territories"},
        {"territory_name": "All Territories", "is_group": 1},
    )
    ensure_doc(
        "Price List",
        {"price_list_name": "Standard Buying"},
        {
            "price_list_name": "Standard Buying",
            "currency": "ETB",
            "buying": 1,
            "selling": 0,
        },
    )
    ensure_doc(
        "Price List",
        {"price_list_name": "Standard Selling"},
        {
            "price_list_name": "Standard Selling",
            "currency": "ETB",
            "buying": 0,
            "selling": 1,
        },
    )
    frappe.db.set_single_value("Buying Settings", "buying_price_list", "Standard Buying")
    frappe.db.set_single_value("Selling Settings", "selling_price_list", "Standard Selling")


def module_settings():
    enabled = {
        "Manufacturing",
        "Stock",
        "Buying",
        "Selling",
        "Quality Management",
        "Accounts",
    }
    disabled = {
        "Assets",
        "HR",
        "Payroll",
        "POS",
        "CRM",
        "Education",
        "Healthcare",
        "Loans",
        "Projects",
        "Support",
        "Website",
    }
    for module in frappe.get_all("Module Def", pluck="name"):
        if module in enabled:
            frappe.db.set_value("Module Def", module, "restrict_to_domain", None)
        if module in disabled:
            frappe.db.set_value("Module Def", module, "restrict_to_domain", "Disabled")
    for workspace in ["Website", "CRM", "Projects", "Support", "Assets"]:
        if frappe.db.exists("Workspace", workspace):
            frappe.db.set_value("Workspace", workspace, "is_hidden", 1)


def setup_company():
    ensure_doc("UOM", {"uom_name": "Nos"}, {"uom_name": "Nos", "enabled": 1})
    if not frappe.db.exists("Company", COMPANY):
        company = frappe.get_doc(
            {
                "doctype": "Company",
                "company_name": COMPANY,
                "abbr": ABBR,
                "default_currency": "ETB",
                "country": "Ethiopia",
            }
        )
        company.insert(ignore_permissions=True)
    frappe.defaults.set_user_default("Company", COMPANY, ADMIN_EMAIL)


def setup_fiscal_year():
    current_year = date.today().year
    year = str(current_year)
    fiscal_year = ensure_doc(
        "Fiscal Year",
        {"year": year},
        {
            "year": year,
            "year_start_date": f"{current_year}-01-01",
            "year_end_date": f"{current_year}-12-31",
            "disabled": 0,
        },
    )
    if not any(row.company == COMPANY for row in fiscal_year.companies):
        fiscal_year.append("companies", {"company": COMPANY})
        fiscal_year.save(ignore_permissions=True)


def setup_warehouses():
    root = frappe.db.get_value(
        "Warehouse", {"company": COMPANY, "is_group": 1, "parent_warehouse": ["is", "not set"]}, "name"
    )
    if not root:
        root = f"All Warehouses - {ABBR}"
    for warehouse in ["Incoming Store", "WIP Store", "QC Hold", "Finished Goods"]:
        ensure_doc(
            "Warehouse",
            {"warehouse_name": warehouse, "company": COMPANY},
            {
                "warehouse_name": warehouse,
                "company": COMPANY,
                "parent_warehouse": root,
                "is_group": 0,
            },
        )


def setup_item_groups():
    all_groups = frappe.db.get_value("Item Group", {"is_group": 1, "parent_item_group": ["is", "not set"]}, "name")
    all_groups = all_groups or "All Item Groups"
    tree = {
        "Received Components": ["MDF Panels", "Speaker Driver Parts", "Hardware & Wiring"],
        "Sub-assemblies": ["Assembled Box", "Assembled Driver Unit"],
        "Finished Goods": ["Finished Speaker"],
    }
    for parent, children in tree.items():
        ensure_doc(
            "Item Group",
            {"item_group_name": parent},
            {"item_group_name": parent, "parent_item_group": all_groups, "is_group": 1},
        )
        for child in children:
            ensure_doc(
                "Item Group",
                {"item_group_name": child},
                {"item_group_name": child, "parent_item_group": parent, "is_group": 0},
            )


def setup_work_centers():
    for work_center in ["Box Assembly", "Driver Assembly", "Final Assembly + QC"]:
        ensure_doc("Operation", {"name": work_center}, {"name": work_center})
        ensure_doc(
            "Workstation",
            {"workstation_name": work_center},
            {"workstation_name": work_center, "production_capacity": 1},
        )


def setup_items():
    items = [
        ("MDF Panel Set", "MDF Panels", 1),
        ("Speaker Driver Frame", "Speaker Driver Parts", 1),
        ("Magnet", "Speaker Driver Parts", 1),
        ("Voice Coil + Cone Set", "Speaker Driver Parts", 1),
        ("Wiring Harness", "Hardware & Wiring", 1),
        ("Terminal Cup + Hardware", "Hardware & Wiring", 1),
        ("Speaker Model X", "Finished Speaker", 1),
    ]
    for item_code, group, is_stock_item in items:
        doc = ensure_doc(
            "Item",
            {"item_code": item_code},
            {
                "item_code": item_code,
                "item_name": item_code,
                "item_group": group,
                "stock_uom": "Nos",
                "is_stock_item": is_stock_item,
                "include_item_in_manufacturing": 1,
                "has_batch_no": 1 if group == "Finished Speaker" else 0,
                "create_new_batch": 1 if group == "Finished Speaker" else 0,
                "inspection_required_before_purchase": 1 if item_code == "MDF Panel Set" else 0,
                "inspection_required_before_delivery": 0,
            },
        )
        if group == "Finished Speaker":
            doc.has_batch_no = 1
            doc.create_new_batch = 1
            doc.save(ignore_permissions=True)


def setup_bom():
    if frappe.db.exists("BOM", {"item": "Speaker Model X", "docstatus": 1}):
        return
    bom = frappe.get_doc(
        {
            "doctype": "BOM",
            "item": "Speaker Model X",
            "company": COMPANY,
            "quantity": 1,
            "uom": "Nos",
            "is_active": 1,
            "is_default": 1,
            "with_operations": 1,
            "operations": [
                {"operation": "Box Assembly", "workstation": "Box Assembly", "time_in_mins": 15},
                {"operation": "Driver Assembly", "workstation": "Driver Assembly", "time_in_mins": 20},
                {"operation": "Final Assembly + QC", "workstation": "Final Assembly + QC", "time_in_mins": 10},
            ],
            "items": [
                {"item_code": "MDF Panel Set", "qty": 1, "uom": "Nos", "operation": "Box Assembly"},
                {"item_code": "Speaker Driver Frame", "qty": 1, "uom": "Nos", "operation": "Driver Assembly"},
                {"item_code": "Magnet", "qty": 1, "uom": "Nos", "operation": "Driver Assembly"},
                {"item_code": "Voice Coil + Cone Set", "qty": 1, "uom": "Nos", "operation": "Driver Assembly"},
                {"item_code": "Wiring Harness", "qty": 1, "uom": "Nos", "operation": "Final Assembly + QC"},
                {"item_code": "Terminal Cup + Hardware", "qty": 1, "uom": "Nos", "operation": "Final Assembly + QC"},
            ],
        }
    )
    bom.insert(ignore_permissions=True)
    bom.submit()


def setup_quality_templates():
    templates = {
        "Incoming Check": ["MDF panels no cracks", "Driver parts complete", "Wiring no damage"],
        "Final Speaker Test": [
            "Sound plays without distortion",
            "No rattling or buzzing",
            "No visible physical defects",
        ],
    }
    for template, checks in templates.items():
        if frappe.db.exists("Quality Inspection Template", template):
            continue
        doc = frappe.get_doc({"doctype": "Quality Inspection Template", "quality_inspection_template_name": template})
        for check in checks:
            doc.append("item_quality_inspection_parameter", {"specification": check})
        doc.insert(ignore_permissions=True)


def setup_customers():
    for customer in ["Agent-01", "Agent-02", "Agent-03"]:
        ensure_doc(
            "Customer",
            {"customer_name": customer},
            {
                "customer_name": customer,
                "customer_type": "Company",
                "customer_group": "Agents",
                "territory": "All Territories",
            },
        )


def create_material_receipt():
    if frappe.db.exists("Purchase Receipt", {"supplier": "Speaker Sample Supplier"}):
        return frappe.get_last_doc("Purchase Receipt", {"supplier": "Speaker Sample Supplier"})
    ensure_doc("Supplier", {"supplier_name": "Speaker Sample Supplier"}, {"supplier_name": "Speaker Sample Supplier"})
    receipt = frappe.get_doc(
        {
            "doctype": "Purchase Receipt",
            "supplier": "Speaker Sample Supplier",
            "company": COMPANY,
            "currency": "ETB",
            "conversion_rate": 1,
            "buying_price_list": "Standard Buying",
            "price_list_currency": "ETB",
            "plc_conversion_rate": 1,
            "set_warehouse": f"Incoming Store - {ABBR}",
            "posting_date": nowdate(),
            "items": [
                {"item_code": "MDF Panel Set", "qty": 10, "rate": 100, "warehouse": f"Incoming Store - {ABBR}"},
                {"item_code": "Speaker Driver Frame", "qty": 10, "rate": 80, "warehouse": f"Incoming Store - {ABBR}"},
                {"item_code": "Magnet", "qty": 10, "rate": 50, "warehouse": f"Incoming Store - {ABBR}"},
                {"item_code": "Voice Coil + Cone Set", "qty": 10, "rate": 60, "warehouse": f"Incoming Store - {ABBR}"},
                {"item_code": "Wiring Harness", "qty": 10, "rate": 20, "warehouse": f"Incoming Store - {ABBR}"},
                {"item_code": "Terminal Cup + Hardware", "qty": 10, "rate": 25, "warehouse": f"Incoming Store - {ABBR}"},
            ],
        }
    )
    receipt.insert(ignore_permissions=True)
    inspection = create_quality_inspection("Incoming Check", "MDF Panel Set", "Purchase Receipt", receipt.name)
    receipt.reload()
    receipt.items[0].quality_inspection = inspection.name
    receipt.submit()
    return receipt


def create_quality_inspection(template, item_code, reference_type=None, reference_name=None):
    existing = frappe.db.exists(
        "Quality Inspection",
        {
            "quality_inspection_template": template,
            "item_code": item_code,
            "reference_type": reference_type,
            "reference_name": reference_name,
            "docstatus": 1,
        },
    )
    if existing:
        return frappe.get_doc("Quality Inspection", existing)

    doc = frappe.get_doc(
        {
            "doctype": "Quality Inspection",
            "inspection_type": "Incoming" if template == "Incoming Check" else "Outgoing",
            "reference_type": reference_type,
            "reference_name": reference_name,
            "item_code": item_code,
            "quality_inspection_template": template,
            "inspected_by": ADMIN_EMAIL,
            "sample_size": 1,
        }
    )
    doc.insert(ignore_permissions=True)
    for reading in doc.readings:
        reading.manual_inspection = 1
        reading.value = "Accepted"
        reading.reading_value = "Accepted"
        reading.status = "Accepted"
    doc.status = "Accepted"
    doc.save(ignore_permissions=True)
    doc.submit()
    return doc


def create_work_order():
    existing = frappe.db.exists("Work Order", {"production_item": "Speaker Model X"})
    if existing:
        return frappe.get_doc("Work Order", existing)
    bom = frappe.db.get_value("BOM", {"item": "Speaker Model X", "docstatus": 1}, "name")
    work_order = frappe.get_doc(
        {
            "doctype": "Work Order",
            "production_item": "Speaker Model X",
            "bom_no": bom,
            "qty": 5,
            "company": COMPANY,
            "wip_warehouse": f"WIP Store - {ABBR}",
            "fg_warehouse": f"Finished Goods - {ABBR}",
        }
    )
    work_order.insert(ignore_permissions=True)
    work_order.submit()
    return work_order


def stock_entry(items, from_warehouse, to_warehouse, purpose="Material Transfer"):
    entry = frappe.get_doc(
        {
            "doctype": "Stock Entry",
            "stock_entry_type": purpose,
            "purpose": purpose,
            "company": COMPANY,
            "from_warehouse": from_warehouse,
            "to_warehouse": to_warehouse,
            "items": items,
        }
    )
    entry.insert(ignore_permissions=True)
    entry.submit()
    return entry


def verify_flow():
    receipt = create_material_receipt()
    work_order = create_work_order()
    source = f"Incoming Store - {ABBR}"
    wip = f"WIP Store - {ABBR}"
    qc = f"QC Hold - {ABBR}"
    fg = f"Finished Goods - {ABBR}"
    if not frappe.db.exists("Stock Entry", {"to_warehouse": wip}):
        stock_entry(
            [{"item_code": "MDF Panel Set", "qty": 5, "s_warehouse": source, "t_warehouse": wip}],
            source,
            wip,
        )
    existing_qc_entry = frappe.db.exists("Stock Entry", {"to_warehouse": qc})
    if existing_qc_entry:
        qc_entry = frappe.get_doc("Stock Entry", existing_qc_entry)
    else:
        qc_entry = stock_entry(
            [{"item_code": "Speaker Model X", "qty": 5, "t_warehouse": qc, "allow_zero_valuation_rate": 1}],
            None,
            qc,
            "Material Receipt",
        )
    create_quality_inspection("Final Speaker Test", "Speaker Model X", "Stock Entry", qc_entry.name)
    if not frappe.db.exists("Stock Entry", {"to_warehouse": fg}):
        stock_entry(
            [{"item_code": "Speaker Model X", "qty": 5, "s_warehouse": qc, "t_warehouse": fg, "allow_zero_valuation_rate": 1}],
            qc,
            fg,
        )
    if not frappe.db.exists("Delivery Note", {"customer": "Agent-01"}):
        note = frappe.get_doc(
            {
                "doctype": "Delivery Note",
                "customer": "Agent-01",
                "company": COMPANY,
                "currency": "ETB",
                "conversion_rate": 1,
                "selling_price_list": "Standard Selling",
                "price_list_currency": "ETB",
                "plc_conversion_rate": 1,
                "posting_date": nowdate(),
                "items": [{"item_code": "Speaker Model X", "qty": 1, "warehouse": fg, "rate": 500}],
            }
        )
        note.insert(ignore_permissions=True)
        note.submit()


setup_required_defaults()
setup_company()
setup_fiscal_year()
module_settings()
setup_warehouses()
setup_item_groups()
setup_work_centers()
setup_items()
setup_bom()
setup_quality_templates()
setup_customers()
verify_flow()
frappe.db.commit()
print("Speaker ERPNext provisioning complete.")
