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
    
    script_name = frappe.db.get_value("Client Script", {"dt": "Item", "view": "List"}, "name")
    
    # Custom JS code to inject Edit and Delete buttons, hiding the like/comment icons
    js_code = """
frappe.listview_settings['Item'] = {
    refresh: function(listview) {
        // Hide standard comment and like elements on the right of the row
        $('.list-row-right .comment-count, .list-row-right .like-action').css('display', 'none');
        
        // Hide header heart column label if present
        $('.list-row-head .list-row-right').css('visibility', 'hidden');

        listview.container.find('.list-row').each(function() {
            let $row = $(this);
            // Get item ID (name) from data-name attribute on row
            let name = $row.attr('data-name');
            if (!name) {
                // Fallback: search in subject link
                let link = $row.find('a[href^="/app/item/"]').attr('href');
                if (link) {
                    name = decodeURIComponent(link.split('/').pop());
                }
            }
            
            if (!name) return;

            // Ensure we only add buttons once
            if ($row.find('.custom-list-actions').length === 0) {
                let $right = $row.find('.list-row-right');
                
                // Show the container box so our buttons display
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
    }
};
"""

    if script_name:
        doc = frappe.get_doc("Client Script", script_name)
        doc.script = js_code
        doc.save(ignore_permissions=True)
        print("Successfully updated existing Item List Client Script.")
    else:
        doc = frappe.get_doc({
            "doctype": "Client Script",
            "name": "Item List Custom Actions",
            "dt": "Item",
            "view": "List",
            "enabled": 1,
            "script": js_code
        })
        doc.insert(ignore_permissions=True)
        print("Successfully created new Item List Client Script.")

    frappe.db.commit()
    frappe.clear_cache()
    print("Database committed and cache cleared.")

if __name__ == "__main__":
    main()
