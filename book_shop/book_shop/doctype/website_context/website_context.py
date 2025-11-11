# -*- coding: utf-8 -*-
# Copyright (c) 2017, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe.model.document import Document
import datetime
import pyotp, os
from pyqrcode import create as qrcreate
from six import BytesIO
from datetime import date, datetime, time
from frappe.utils import getdate, add_months, add_to_date, nowdate, today, now
from frappe.utils import get_url, get_datetime, time_diff_in_seconds
from frappe.utils import cint
import frappe.handler
import frappe.client
import json
import requests
from frappe.utils.response import build_response
from frappe import _
from six.moves.urllib.parse import urlparse, urlencode
from base64 import b64encode, b32encode
from datetime import datetime
from frappe.utils.password import update_password as _update_password
from frappe.utils.password_strength import test_password_strength as _test_password_strength

@frappe.whitelist(allow_guest=True)
def update_website_context(context):
	try:
		authors=frappe.db.get_all("Author", fields=['author_name', 'route'], filters={'enabled':1},limit_page_length=10000)
		context.authors=authors
		publications=frappe.db.get_all("Publisher", fields=['publisher_name', 'route'], filters={'enabled':1},limit_page_length=10000)
		context.publications=publications

	except Exception:
		frappe.log_error(frappe.get_traceback(), "book_shop.book_shop.doctype.website_context.update_website_context") 			

