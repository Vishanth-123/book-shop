# -*- coding: utf-8 -*-
# Copyright (c) 2019, sivaranjani and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe

@frappe.whitelist(allow_guest=True)
def update_website_context(context):
	try:
		authors=frappe.db.get_all("Author", fields=['author_name', 'route'], filters={'enabled':1},limit_page_length=10000)
		context.authors=authors
		publications=frappe.db.get_all("Publisher", fields=['publisher_name', 'route'], filters={'enabled':1},limit_page_length=10000)
		context.publications=publications

	except Exception:
		frappe.log_error(frappe.get_traceback(), "book_shop.book_shop.doctype.website_context.update_website_context") 			

@frappe.whitelist(allow_guest=True)
def get_context(context):
	context.siva="siva"