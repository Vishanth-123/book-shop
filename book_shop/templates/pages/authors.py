# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
# import frappe
# from _future_ import unicode_literals
import frappe
import frappe.utils
import json
from frappe import _
from frappe.utils import getdate,nowdate,today
from datetime import date
import datetime 

@frappe.whitelist(allow_guest=True)
def get_context(context):
	authour=frappe.db.get_all('Author', fields=["author_name","route","avatar"], filters={"published":1},order_by = "author_name", limit_page_length=10000)
	context.authour=authour