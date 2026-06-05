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
    pr_list = frappe.get_all("Purchase Receipt", fields=["name", "docstatus", "posting_date", "posting_time"])
    print("All Purchase Receipts:")
    for pr in pr_list:
        print(f"  Name: {pr.name}, DocStatus: {pr.docstatus}, Date: {pr.posting_date}, Time: {pr.posting_time}")
        
    print("\nRecent Stock Entries:")
    se_list = frappe.get_all("Stock Entry", fields=["name", "docstatus", "posting_date", "posting_time", "stock_entry_type"])
    for se in se_list:
        print(f"  Name: {se.name}, DocStatus: {se.docstatus}, Date: {se.posting_date}, Type: {se.stock_entry_type}")

if __name__ == "__main__":
    main()
