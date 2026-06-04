"""
Moh Speaker — End-to-end branding provisioning for ERPNext v15.
Replaces all Frappe/ERPNext branding with Moh Speaker identity.

Run inside the backend container:
  /home/frappe/frappe-bench/env/bin/python /home/frappe/provision/provision_branding.py
"""
import frappe
import os
import shutil

SITES_PATH = "/home/frappe/frappe-bench/sites"
ASSETS_PATH = "/home/frappe/provision/assets"
COMPANY = "Moh Speaker"
BRAND_NAME = "Moh Speaker ERP"

os.chdir(SITES_PATH)
frappe.init(site="Mohspeaker.local", sites_path=SITES_PATH)
frappe.connect()


# ---------------------------------------------------------------------------
# 1. Upload brand assets to the site's public/files directory
# ---------------------------------------------------------------------------
def upload_asset(filename, source_path):
    """Copy a file into the site's public/files and register it in Frappe."""
    dest_dir = frappe.get_site_path("public", "files")
    dest_path = os.path.join(dest_dir, filename)

    # Copy the file
    if os.path.exists(source_path):
        shutil.copy2(source_path, dest_path)
        print(f"  Copied {source_path} -> {dest_path}")
    else:
        print(f"  WARNING: Source not found: {source_path}")
        return None

    file_url = f"/files/{filename}"

    # Register in Frappe's File doctype if not already there
    existing = frappe.db.exists("File", {"file_url": file_url})
    if not existing:
        file_doc = frappe.get_doc({
            "doctype": "File",
            "file_name": filename,
            "file_url": file_url,
            "is_private": 0,
            "folder": "Home/Attachments",
        })
        file_doc.insert(ignore_permissions=True)
        print(f"  Registered file: {file_url}")
    else:
        print(f"  File already registered: {file_url}")

    return file_url


print("=" * 60)
print("MOH SPEAKER — BRANDING PROVISIONING")
print("=" * 60)

print("\n[1/6] Uploading brand assets...")
logo_url = upload_asset("moh-speaker-logo.png", os.path.join(ASSETS_PATH, "logo.png"))
favicon_url = upload_asset("moh-speaker-favicon.png", os.path.join(ASSETS_PATH, "favicon.png"))


# ---------------------------------------------------------------------------
# 2. Website Settings — app name, logo, favicon, splash, custom CSS
# ---------------------------------------------------------------------------
print("\n[2/6] Configuring Website Settings...")

CUSTOM_CSS = """
<style>
/* ============================================
   MOH SPEAKER — CUSTOM BRANDING CSS
   Color: Apple Blue #007AFF
   ============================================ */

/* --- Brand Color Variables --- */
:root {
    --brand-primary: #007AFF;
    --brand-primary-dark: #0056CC;
    --brand-primary-light: #4DA3FF;
    --brand-primary-subtle: rgba(0, 122, 255, 0.08);
    --brand-primary-subtle-hover: rgba(0, 122, 255, 0.15);
}

/* --- Hide ALL Frappe/ERPNext branding --- */

/* Powered by footer on website */
.web-footer .footer-powered,
.web-footer [href*="erpnext"],
.web-footer [href*="frappe"],
footer .footer-powered,
footer [href*="erpnext.com"],
footer [href*="frappe.io"] {
    display: none !important;
}

/* Powered by on login page */
.page-card-body .text-muted a[href*="frappe"],
.page-card-body .text-muted a[href*="erpnext"],
.login-content .page-card .page-card-body > div:last-child a[href*="frappe.io"],
.login-content .page-card .page-card-body > div:last-child a[href*="erpnext.com"] {
    display: none !important;
}

/* "Built on Frappe" / "Powered by ERPNext" anywhere */
[title*="Frappe"],
.frappe-badge,
.powered-by-frappe {
    display: none !important;
}

/* Help menu Frappe/ERPNext links */
.dropdown-menu a[href*="frappe.io"],
.dropdown-menu a[href*="erpnext.com"],
.dropdown-menu a[href*="discuss.frappe.io"],
.dropdown-menu a[href*="docs.erpnext.com"] {
    display: none !important;
}

/* --- Login Page Styling --- */
body[data-page="login"] .page-card {
    border-top: 3px solid var(--brand-primary) !important;
}

body[data-page="login"] .page-card .page-card-head {
    border-bottom: 1px solid rgba(0, 122, 255, 0.15);
}

body[data-page="login"] .btn-primary,
body[data-page="login"] .btn-primary-dark {
    background-color: var(--brand-primary) !important;
    border-color: var(--brand-primary) !important;
}

body[data-page="login"] .btn-primary:hover,
body[data-page="login"] .btn-primary-dark:hover {
    background-color: var(--brand-primary-dark) !important;
    border-color: var(--brand-primary-dark) !important;
}

/* --- Navbar Styling --- */
.navbar .navbar-brand img.app-logo {
    max-height: 28px;
    width: auto;
}

/* --- Primary Buttons — Apple Blue --- */
.btn-primary {
    background-color: var(--brand-primary) !important;
    border-color: var(--brand-primary) !important;
}

.btn-primary:hover, .btn-primary:focus {
    background-color: var(--brand-primary-dark) !important;
    border-color: var(--brand-primary-dark) !important;
}

.btn-primary:active {
    background-color: #004AAD !important;
    border-color: #004AAD !important;
}

/* --- Links — Apple Blue --- */
a, .like-disabled-input a, .sidebar-menu a:hover {
    color: var(--brand-primary);
}

/* --- Active/Selected states --- */
.frappe-control .ql-snow .ql-stroke {
    stroke: var(--brand-primary);
}

.list-row:hover {
    background-color: var(--brand-primary-subtle) !important;
}

.sidebar-menu .selected, .sidebar-menu a.selected {
    color: var(--brand-primary) !important;
    border-right-color: var(--brand-primary) !important;
}

/* --- Indicator Blue --- */
.indicator-pill.blue, .indicator.blue {
    background-color: var(--brand-primary);
    color: #fff;
}

/* --- Page Head Actions --- */
.page-head .page-actions .btn-primary-dark,
.page-head .page-actions .primary-action {
    background-color: var(--brand-primary) !important;
    border-color: var(--brand-primary) !important;
    color: #fff !important;
}

.page-head .page-actions .btn-primary-dark:hover,
.page-head .page-actions .primary-action:hover {
    background-color: var(--brand-primary-dark) !important;
    border-color: var(--brand-primary-dark) !important;
}

/* --- Checkbox / Toggle --- */
.frappe-control input[type="checkbox"]:checked {
    accent-color: var(--brand-primary);
}

/* --- Progress bars --- */
.progress-bar {
    background-color: var(--brand-primary) !important;
}

/* --- Splash Screen --- */
#splash .splash-logo {
    max-width: 120px;
}

</style>
"""

ws = frappe.get_doc("Website Settings", "Website Settings")
ws.app_name = BRAND_NAME
if logo_url:
    ws.app_logo = logo_url
    ws.splash_image = logo_url
    ws.banner_image = logo_url
if favicon_url:
    ws.favicon = favicon_url
ws.head_html = CUSTOM_CSS
ws.disable_signup = 1
ws.save(ignore_permissions=True)
print("  Website Settings updated.")


# ---------------------------------------------------------------------------
# 3. Navbar Settings — desk logo
# ---------------------------------------------------------------------------
print("\n[3/6] Configuring Navbar Settings...")

navbar = frappe.get_doc("Navbar Settings")
if logo_url:
    navbar.app_logo = logo_url
navbar.save(ignore_permissions=True)
print("  Navbar Settings updated.")


# ---------------------------------------------------------------------------
# 4. System Settings — app name, disable email footer
# ---------------------------------------------------------------------------
print("\n[4/6] Configuring System Settings...")

frappe.db.set_single_value("System Settings", "app_name", BRAND_NAME)
frappe.db.set_single_value("System Settings", "disable_standard_email_footer", 1)
print("  System Settings updated.")


# ---------------------------------------------------------------------------
# 5. Letter Head — for print formats
# ---------------------------------------------------------------------------
print("\n[5/6] Creating Letter Head...")

letterhead_name = "Moh Speaker"
if not frappe.db.exists("Letter Head", letterhead_name):
    logo_html = ""
    if logo_url:
        logo_html = f'<img src="{logo_url}" style="max-height:60px;">'

    letterhead = frappe.get_doc({
        "doctype": "Letter Head",
        "letter_head_name": letterhead_name,
        "source": "HTML",
        "content": f"""
            <div style="text-align:center; padding:15px 0 10px 0; border-bottom:2px solid #007AFF;">
                {logo_html}
                <h2 style="margin:8px 0 2px 0; color:#1a1a1a; font-size:20px; font-weight:600;">
                    Moh Speaker
                </h2>
                <p style="margin:0; font-size:12px; color:#666;">
                    Speaker Manufacturing &amp; Distribution
                </p>
                <p style="margin:2px 0 0 0; font-size:11px; color:#999;">
                    Addis Ababa, Ethiopia &nbsp;|&nbsp; info@mohspeaker.com
                </p>
            </div>
        """,
        "footer_content": """
            <div style="text-align:center; font-size:10px; color:#999; border-top:1px solid #e0e0e0; padding-top:8px; margin-top:15px;">
                <p style="margin:0;">Moh Speaker &mdash; Quality Sound, Engineered in Ethiopia</p>
            </div>
        """,
        "is_default": 1,
    })
    letterhead.insert(ignore_permissions=True)
    print(f"  Created Letter Head: {letterhead_name}")

    # Set as company default
    if frappe.db.exists("Company", COMPANY):
        frappe.db.set_value("Company", COMPANY, "default_letter_head", letterhead_name)
        print(f"  Set as default Letter Head for {COMPANY}")
else:
    print(f"  Letter Head '{letterhead_name}' already exists.")


# ---------------------------------------------------------------------------
# 6. Clean up help menu links to Frappe/ERPNext
# ---------------------------------------------------------------------------
print("\n[6/6] Cleaning up help menu...")

navbar = frappe.get_doc("Navbar Settings")
for item in navbar.help_dropdown:
    url = (item.route or "").lower()
    if "frappe" in url or "erpnext" in url or "discuss" in url:
        item.hidden = 1
        print(f"  Hidden help menu link: {item.route}")

navbar.save(ignore_permissions=True)


# ---------------------------------------------------------------------------
# Done
# ---------------------------------------------------------------------------
frappe.db.commit()
frappe.clear_cache()

print("\n" + "=" * 60)
print("BRANDING COMPLETE!")
print("=" * 60)
print(f"""
  Brand Name:    {BRAND_NAME}
  Logo:          {logo_url}
  Favicon:       {favicon_url}
  Letterhead:    {letterhead_name}
  Color:         #007AFF (Apple Blue)
  
  Please hard-refresh your browser (Ctrl+Shift+R) to see changes.
""")
