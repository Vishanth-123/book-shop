# -*- coding: utf-8 -*-
from __future__ import unicode_literals
from . import __version__ as app_version

app_name = "book_shop"
app_title = "Book Shop"
app_publisher = "Valiantsystems.com"
app_description = "author and book based vertical"
app_icon = "octicon octicon-file-directory"
app_color = "grey"
app_email = "infor@valiantsystems.com"
app_license = "MIT"

# Includes in <head>
# ------------------
doctype_js = {
	"Discounts" : "public/js/discount.js",
}
# include js, css files in header of desk.html
# app_include_css = "/assets/book_shop/css/book_shop.css"
# app_include_js = "/assets/book_shop/js/book_shop.js"
fixtures = [
	{
		"doctype": "Custom Field",
		"filters": [
			["name", "in", (
				# Product
				"Product-author",
        "Product-column_break_25",
        "Product-number_of_pages",
        "Product-more_information",
        "Product-book_type",
        "Product-col_1",
        "Product-publisher",
        "Product-published_year",
        "Discounts-discount_authors",
        "Discounts-discount_publishers"
			)]
		]
	}
]

 
# update_website_context = "book_shop.book_shop.website_context.update_website_context"

# include js, css files in header of web template
# web_include_css = "/assets/book_shop/css/book_shop.css"
# web_include_js = "/assets/book_shop/js/book_shop.js"

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
#	"Role": "home_page"
# }

# Website user home page (by function)
# get_website_user_home_page = "book_shop.utils.get_home_page"

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Installation
# ------------

# before_install = "book_shop.install.before_install"
# after_install = "book_shop.install.after_install"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "book_shop.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"Product": {
# 		# "get_context": "book_shop.book_shop.doctype.author.product.get_context",
# 		"validate": "book_shop.book_shop.doctype.author.product.validate",
# 		'onload': "book_shop.book_shop.doctype.author.product.onload",
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"book_shop.tasks.all"
# 	],
# 	"daily": [
# 		"book_shop.tasks.daily"
# 	],
# 	"hourly": [
# 		"book_shop.tasks.hourly"
# 	],
# 	"weekly": [
# 		"book_shop.tasks.weekly"
# 	]
# 	"monthly": [
# 		"book_shop.tasks.monthly"
# 	]
# }

# Testing
# -------

# before_tests = "book_shop.install.before_tests"

# Overriding Whitelisted Methods
# ------------------------------
#
override_whitelisted_methods = {
	# "frappe.desk.doctype.event.event.get_events": "book_shop.event.get_events"
	"ecommerce_business_store.ecommerce_business_store.doctype.product.product.get_context": "book_shop.book_shop.doctype.author.product.get_context",
	"ecommerce_business_store.ecommerce_business_store.doctype.discounts.discounts.get_product_discount": "book_shop.book_shop.api.get_product_discount"

}

