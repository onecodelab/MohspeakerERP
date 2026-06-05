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

def main():
    init_frappe()
    
    # 1. Search for any client script on the "User" doctype
    scripts = frappe.get_all("Client Script", filters={"dt": "User"}, fields=["name", "script", "enabled"])
    print("User Doctype Client Scripts:")
    for s in scripts:
        print(f"  Name: {s.name}, Enabled: {s.enabled}")
        print("--- Script Start ---")
        print(s.script)
        print("--- Script End ---")
        
        # If the script has "frappe.ready", let's fix or disable it
        if "frappe.ready" in s.script:
            print(f"Found 'frappe.ready' in {s.name}. Disabling this script to fix the error...")
            frappe.db.set_value("Client Script", s.name, "enabled", 0)
            
    # 2. Reset password for staff@mohspeaker.com
    email = "staff@mohspeaker.com"
    new_password = "MohSpeaker123!"
    
    if frappe.db.exists("User", email):
        # We use frappe's standard password manager to set the password
        from frappe.utils.password import update_password
        update_password(email, new_password)
        print(f"Successfully reset password for {email} to: {new_password}")
    else:
        print(f"User {email} not found!")

    frappe.db.commit()
    frappe.clear_cache()
    print("Database committed and cache cleared.")

if __name__ == "__main__":
    main()
