
frappe.ui.form.on(cur_frm.doctype, {
    refresh: function(frm) {
        let options = [];
        if (frappe.boot.active_domains.includes(frappe.boot.sysdefaults.domain_constants.services)) {
            options.push('Assigned to Service');
        } else {
            options.push('Assigned to Products');
        }
        options.push('Assigned to Categories')
        options.push('Assigned to Sub Total')
        if (has_common(frappe.user_roles, ['System Manager', 'Admin']) && 
            !frappe.boot.active_domains.includes(frappe.boot.sysdefaults.domain_constants.restaurant) && 
            !frappe.boot.active_domains.includes(frappe.boot.sysdefaults.domain_constants.single_vendor)) {
            options.push('Assigned to Business');
        }
        options.push('Assigned to Delivery Charges');
        options.push('Assigned to Authors');
        options.push('Assigned to Publishers');
        frm.set_df_property('discount_type', 'options', options);
    }
});