"""
Moh Speaker — Add language switcher dropdown next to search option in Navbar
=============================================================================
Patches Frappe's navbar.html and toolbar.js to include a dropdown to switch
between Amharic and English.

Run inside the backend container:
  /home/frappe/frappe-bench/env/bin/python /home/frappe/provision/provision_navbar_language.py
"""

import os
import subprocess

NAVBAR_HTML_PATH = "/home/frappe/frappe-bench/apps/frappe/frappe/public/js/frappe/ui/toolbar/navbar.html"
TOOLBAR_JS_PATH = "/home/frappe/frappe-bench/apps/frappe/frappe/public/js/frappe/ui/toolbar/toolbar.js"

def patch_navbar():
    if not os.path.exists(NAVBAR_HTML_PATH):
        print(f"Error: {NAVBAR_HTML_PATH} not found.")
        return False
        
    with open(NAVBAR_HTML_PATH, "r", encoding="utf-8") as f:
        content = f.read()
        
    # If already patched, clean it up first to apply the updated version cleanly
    if "dropdown-language" in content:
        print("navbar.html is already patched. Cleaning up old patch...")
        start_tag = '<div class="nav-item dropdown dropdown-language"'
        start_idx = content.find(start_tag)
        if start_idx != -1:
            menu_close_idx = content.find('</div>', start_idx + len(start_tag))
            if menu_close_idx != -1:
                main_close_idx = content.find('</div>', menu_close_idx + 6)
                if main_close_idx != -1:
                    end_pos = main_close_idx + 6
                    content = content[:start_idx] + content[end_pos:]
                    print("Old patch cleaned up from navbar.html")

    # Find the start of the search bar div
    search_str = '<div class="input-group search-bar text-muted hidden">'
    idx = content.find(search_str)
    if idx == -1:
        print("Error: Could not find search bar in navbar.html")
        return False
        
    # Find the next </span> after the search bar div
    span_idx = content.find('</span>', idx)
    if span_idx == -1:
        print("Error: Could not find closing span in navbar.html")
        return False
        
    # Find the next </div> that closes the search bar div
    div_close_idx = content.find('</div>', span_idx)
    if div_close_idx == -1:
        print("Error: Could not find closing div in navbar.html")
        return False
        
    insert_pos = div_close_idx + 6
    
    dropdown_html = """
					<div class="nav-item dropdown dropdown-language" style="display: flex; align-items: center; margin-left: 8px; margin-right: 8px;">
						<button class="btn-reset nav-link dropdown-toggle" data-toggle="dropdown" aria-haspopup="true" aria-expanded="false" id="language-switcher-btn" style="padding: 4px 10px; border: 1px solid var(--border-color); border-radius: 4px; font-size: 13px; font-weight: 500; display: flex; align-items: center; gap: 6px; background-color: var(--card-bg); height: 30px; color: var(--text-color);">
							<span id="current-language-label">
								{% if frappe.boot.lang == "am" %}
									አማርኛ
								{% else %}
									English
								{% endif %}
							</span>
							<svg class="es-icon icon-xs" style="width: 10px; height: 10px;"><use href="#es-line-down"></use></svg>
						</button>
						<div class="dropdown-menu dropdown-menu-right" aria-labelledby="language-switcher-btn" id="language-switcher-menu" style="min-width: 100px;">
							<button class="dropdown-item btn-reset" onclick="frappe.ui.toolbar.change_language(&quot;am&quot;)">አማርኛ</button>
							<button class="dropdown-item btn-reset" onclick="frappe.ui.toolbar.change_language(&quot;en&quot;)">English</button>
						</div>
					</div>"""
                    
    content = content[:insert_pos] + dropdown_html + content[insert_pos:]
    with open(NAVBAR_HTML_PATH, "w", encoding="utf-8") as f:
        f.write(content)
    print("Successfully patched navbar.html")
    return True

def patch_toolbar():
    if not os.path.exists(TOOLBAR_JS_PATH):
        print(f"Error: {TOOLBAR_JS_PATH} not found.")
        return False
        
    with open(TOOLBAR_JS_PATH, "r", encoding="utf-8") as f:
        content = f.read()
        
    # If already has change_language but NOT show_add_stock_dialog, clean up to re-apply both
    if "change_language" in content and "show_add_stock_dialog" not in content:
        print("toolbar.js has old patch. Cleaning up to apply new combined patch...")
        patch_start = 'frappe.ui.toolbar.change_language = function'
        idx = content.find(patch_start)
        if idx != -1:
            target_str = 'frappe.provide("frappe.search");'
            target_idx = content.find(target_str)
            if target_idx != -1:
                class_start = 'frappe.ui.toolbar.Toolbar = class {'
                class_idx = content.find(class_start)
                if class_idx != -1:
                    content = content[:target_idx + len(target_str)] + "\n\n" + content[class_idx:]
                    print("Old patch cleaned up from toolbar.js")
                    
    if "change_language" in content and "show_add_stock_dialog" in content:
        print("toolbar.js is already patched and valid. Skipping.")
        return True
        
    target = 'frappe.provide("frappe.search");'
    replacement = target + """

frappe.ui.toolbar.change_language = function(lang) {
	frappe.call({
		method: "frappe.client.set_value",
		args: {
			doctype: "User",
			name: frappe.session.user,
			fieldname: "language",
			value: lang
		},
		callback: function(r) {
			if (!r.exc) {
				window.location.reload();
			}
		}
	});
};

frappe.ui.toolbar.show_add_stock_dialog = function() {
	frappe.db.get_value('Warehouse', {warehouse_name: 'Finished Goods', company: 'Moh Speaker'}, 'name', (r) => {
		let default_wh = r ? r.name : 'Finished Goods - MS';
		
		let d = new frappe.ui.Dialog({
			title: __('አክል ክምችት (Add Stock)'),
			fields: [
				{
					label: __('የምርት ስም (Item Name)'),
					fieldname: 'item_name',
					fieldtype: 'Link',
					options: 'Item',
					reqd: 1
				},
				{
					label: __('መጠን (Quantity)'),
					fieldname: 'qty',
					fieldtype: 'Float',
					reqd: 1
				},
				{
					label: __('የአንዱ ዋጋ (Price per unit)'),
					fieldname: 'price_per_unit',
					fieldtype: 'Currency',
					reqd: 1
				},
				{
					label: __('መጋዘን (Warehouse)'),
					fieldname: 'warehouse',
					fieldtype: 'Link',
					options: 'Warehouse',
					reqd: 1,
					default: default_wh
				},
				{
					label: __('ቀን (Date)'),
					fieldname: 'date',
					fieldtype: 'Date',
					reqd: 1,
					default: frappe.datetime.get_today()
				}
			],
			primary_action_label: __('አስገባ (Submit)'),
			primary_action(values) {
				d.hide();
				
				frappe.call({
					method: 'frappe.client.insert',
					args: {
						doc: {
							doctype: 'Stock Entry',
							stock_entry_type: 'Material Receipt',
							purpose: 'Material Receipt',
							posting_date: values.date,
							company: 'Moh Speaker',
							items: [
								{
									item_code: values.item_name,
									qty: values.qty,
									t_warehouse: values.warehouse,
									basic_rate: values.price_per_unit
								}
							]
						}
					},
					callback: function(insert_res) {
						if (!insert_res.exc && insert_res.message) {
							let doc = insert_res.message;
							frappe.call({
								method: 'frappe.client.submit',
								args: {
									doc: doc
								},
								callback: function(submit_res) {
									if (!submit_res.exc) {
										frappe.msgprint({
											title: __('ስኬት (Success)'),
											message: __('ክምችት ተጨምሯል'),
											indicator: 'green'
										});
										if (cur_frm && cur_frm.doctype === 'Stock Entry') {
											cur_frm.reload_doc();
										} else if (cur_list) {
											cur_list.refresh();
										}
									}
								}
							});
						}
					}
				});
			}
		});
		d.show();
	});
};"""

    if target in content:
        content = content.replace(target, replacement)
        with open(TOOLBAR_JS_PATH, "w", encoding="utf-8") as f:
            f.write(content)
        print("Successfully patched toolbar.js")
        return True
    else:
        print("Error: Could not find target in toolbar.js")
        return False

if __name__ == "__main__":
    p1 = patch_navbar()
    p2 = patch_toolbar()
    if p1 and p2:
        print("Patches applied successfully. Rebuilding assets...")
        os.chdir("/home/frappe/frappe-bench")
        
        # Build assets for frappe using the hard link option
        res = subprocess.run(["bench", "build", "--app", "frappe", "--hard-link"], capture_output=True, text=True)
        print(res.stdout)
        if res.stderr:
            print("Errors during bench build:")
            print(res.stderr)
        
        # Clean up cyclic link if created by esbuild
        cyclic_link = "/home/frappe/frappe-bench/assets/assets"
        if os.path.exists(cyclic_link):
            try:
                os.remove(cyclic_link)
            except Exception:
                pass
                
        # Synchronize assets to shared volume directory
        print("Syncing assets to shared sites/assets_shared...")
        subprocess.run(["mkdir", "-p", "/home/frappe/frappe-bench/sites/assets_shared"], capture_output=True)
        subprocess.run(["sh", "-c", "cp -aL /home/frappe/frappe-bench/assets/. /home/frappe/frappe-bench/sites/assets_shared/"], capture_output=True)
        subprocess.run(["rm", "-f", "/home/frappe/frappe-bench/sites/assets"], capture_output=True)
        subprocess.run(["ln", "-s", "./assets_shared", "/home/frappe/frappe-bench/sites/assets"], capture_output=True)
        print("Assets synchronized and symlinked successfully.")
        
        # Clear cache
        print("Clearing site cache...")
        res_cache = subprocess.run(["bench", "--site", "Mohspeaker.local", "clear-cache"], capture_output=True, text=True)
        print(res_cache.stdout)
        if res_cache.stderr:
            print(res_cache.stderr)
