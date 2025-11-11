# -*- coding: utf-8 -*-
# Copyright (c) 2018, info@valiantsystems.com and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe.website.website_generator import WebsiteGenerator
from frappe.utils import touch_file
import os
from frappe import msgprint, _
from frappe.core.doctype.domain_settings.domain_settings import get_active_domains
from frappe.utils import cstr, cint, flt, comma_or, getdate, nowdate, formatdate, format_time

# def onload(doc, method):
# 	pass
# 	# doc.get_context(context)

# def validate(doc, method):
# 	doc = frappe.get_doc("Product", reference_name)
# 	context = get_context(doc)
# 	context.update({ "siva": "sample" })

# def get_context(doc, context):
# 	print "--------------------------ii----"
# 	context.siva="kartheek"
# 	context.Siva="kartheek"