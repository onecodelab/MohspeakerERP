import os
import subprocess
import frappe

SITES_PATH = "/home/frappe/frappe-bench/sites"
SITE_NAME = "Mohspeaker.local"
ITEM_LIST_JS_PATH = "/home/frappe/frappe-bench/apps/erpnext/erpnext/stock/doctype/item/item_list.js"

def init_frappe():
    os.chdir(SITES_PATH)
    frappe.init(site=SITE_NAME, sites_path=SITES_PATH)
    frappe.connect()
    frappe.set_user("Administrator")
    print(f"Connected to site: {SITE_NAME}")

def patch_js_file():
    if not os.path.exists(ITEM_LIST_JS_PATH):
        print(f"Error: {ITEM_LIST_JS_PATH} not found!")
        return False

    with open(ITEM_LIST_JS_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    # Clean up old patch if any
    if "custom-list-actions" in content or "refresh: function" in content:
        print("item_list.js is already patched. Resetting to original clean file first...")
        # Restore standard content first
        standard_content = """frappe.listview_settings["Item"] = {
	add_fields: [
		"item_name",
		"stock_uom",
		"item_group",
		"image",
		"has_variants",
		"end_of_life",
		"disabled",
		"variant_of",
	],
	filters: [["disabled", "=", "0"]],

	get_indicator: function (doc) {
		if (doc.disabled) {
			return [__("Disabled"), "grey", "disabled,=,Yes"];
		} else if (doc.end_of_life && doc.end_of_life < frappe.datetime.get_today()) {
			return [__("Expired"), "grey", "end_of_life,<,Today"];
		} else if (doc.has_variants) {
			return [__("Template"), "orange", "has_variants,=,Yes"];
		} else if (doc.variant_of) {
			return [__("Variant"), "green", "variant_of,=," + doc.variant_of];
		}
	},

	reports: [
		{
			name: "Stock Summary",
			route: "/app/stock-balance",
		},
		{
			name: "Stock Ledger",
			report_type: "Script Report",
		},
		{
			name: "Stock Balance",
			report_type: "Script Report",
		},
		{
			name: "Stock Projected Qty",
			report_type: "Script Report",
		},
	],
};

frappe.help.youtube_id["Item"] = "qXaEwld4_Ps";
"""
        content = standard_content

    # Let's insert the refresh function right before the closing of frappe.listview_settings["Item"] = { ... };
    target_pos = content.find("reports: [")
    if target_pos == -1:
        print("Error: Could not find reports insertion target in item_list.js")
        return False
        
    refresh_function = """refresh: function(listview) {
		// Hide standard comment and like elements on the right of the row
		$('.list-row-right .comment-count, .list-row-right .like-action').css('display', 'none');
		
		// Hide header heart column label if present
		$('.list-row-head .list-row-right').css('visibility', 'hidden');

		listview.container.find('.list-row').each(function() {
			let $row = $(this);
			let name = $row.attr('data-name');
			if (!name) {
				let link = $row.find('a[href^="/app/item/"]').attr('href');
				if (link) {
					name = decodeURIComponent(link.split('/').pop());
				}
			}
			
			if (!name) return;

			// Ensure we only add buttons once
			if ($row.find('.custom-list-actions').length === 0) {
				let $right = $row.find('.list-row-right');
				
				$right.css('display', 'flex').css('align-items', 'center').css('gap', '6px');

				let $actions = $('<div class="custom-list-actions" style="display: flex; gap: 6px; align-items: center;"></div>');

				// Edit Button
				let $edit_btn = $(`
					<button class="btn btn-xs btn-default" style="padding: 2px 8px; border: 1px solid var(--border-color); border-radius: 4px; font-size: 11px; display: flex; align-items: center; gap: 3px; cursor: pointer; background-color: var(--card-bg); color: var(--text-color);">
						<svg class="icon icon-xs" style="width: 10px; height: 10px;"><use href="#es-line-edit"></use></svg>
						Edit
					</button>
				`);
				$edit_btn.on('click', function(e) {
					e.stopPropagation();
					e.preventDefault();
					frappe.set_route('Form', 'Item', name);
				});

				// Delete Button
				let $delete_btn = $(`
					<button class="btn btn-xs btn-danger" style="padding: 2px 8px; border: 1px solid #ff3b30; border-radius: 4px; font-size: 11px; display: flex; align-items: center; gap: 3px; cursor: pointer; background-color: #ff3b30; color: white;">
						<svg class="icon icon-xs" style="width: 10px; height: 10px; fill: white; stroke: white;"><use href="#es-line-trash"></use></svg>
						Delete
					</button>
				`);
				$delete_btn.on('click', function(e) {
					e.stopPropagation();
					e.preventDefault();
					frappe.confirm(__('Are you sure you want to delete item <b>{0}</b>?', [name]), function() {
						frappe.call({
							method: 'frappe.client.delete',
							args: {
								doctype: 'Item',
								name: name
							},
							callback: function(r) {
								if (!r.exc) {
									frappe.show_alert({message: __('Item deleted successfully'), indicator: 'green'});
									listview.refresh();
								}
							}
						});
					});
				});

				$actions.append($edit_btn).append($delete_btn);
				$right.append($actions);
			}
		});
	},

	"""

    # Insert it right before "reports: ["
    new_content = content[:target_pos] + refresh_function + content[target_pos:]
    
    with open(ITEM_LIST_JS_PATH, "w", encoding="utf-8") as f:
        f.write(new_content)
    
    print("Successfully patched item_list.js source file.")
    return True

def clean_database_client_scripts():
    # Remove database version to avoid conflict
    frappe.db.delete("Client Script", {"dt": "Item", "view": "List"})
    frappe.db.commit()
    print("Cleaned up database Client Script for Item list view.")

def rebuild_and_sync():
    print("Rebuilding erpnext assets...")
    os.chdir("/home/frappe/frappe-bench")
    
    # Rebuild erpnext assets
    res = subprocess.run(["bench", "build", "--app", "erpnext", "--hard-link"], capture_output=True, text=True)
    print(res.stdout)
    if res.stderr:
        print(res.stderr)
        
    # Sync assets
    print("Syncing assets to shared sites/assets_shared...")
    subprocess.run(["mkdir", "-p", "/home/frappe/frappe-bench/sites/assets_shared"], capture_output=True)
    subprocess.run(["sh", "-c", "cp -aL /home/frappe/frappe-bench/assets/. /home/frappe/frappe-bench/sites/assets_shared/"], capture_output=True)
    subprocess.run(["rm", "-f", "/home/frappe/frappe-bench/sites/assets"], capture_output=True)
    subprocess.run(["ln", "-s", "./assets_shared", "/home/frappe/frappe-bench/sites/assets"], capture_output=True)
    print("Assets synchronized successfully.")
    
    # Clear site cache
    print("Clearing cache...")
    res_cache = subprocess.run(["bench", "--site", "Mohspeaker.local", "clear-cache"], capture_output=True, text=True)
    print(res_cache.stdout)

def main():
    init_frappe()
    clean_database_client_scripts()
    if patch_js_file():
        rebuild_and_sync()
        print("All steps finished successfully!")

if __name__ == "__main__":
    main()
