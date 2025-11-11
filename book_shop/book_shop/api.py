# -*- coding: utf-8 -*-
# Copyright (c) 2018, info@valiantsystems.com and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
import json
import math
from frappe import format_value, _
from frappe.model.document import Document
from frappe.utils import flt, cint, cstr, getdate, nowdate, today, fmt_money,add_days
from ecommerce_business_store.ecommerce_business_store.api import check_domain, get_today_date
from frappe.model.naming import make_autoname
from ecommerce_business_store.utils.setup import get_settings_value_from_domain
from urllib.parse import unquote
from six import iteritems, text_type, string_types

@frappe.whitelist(allow_guest=True)
def get_product_discount(product, qty=1, rate=None, customer_id=None, website_type=None, attribute_id=None, product_array=None):
	frappe.log_error("Customer App","Check book app")
	if attribute_id:
		if isinstance(attribute_id, string_types):
			if attribute_id.find('[')!=-1:
				attribute_id = json.loads(attribute_id)
				if isinstance(attribute_id, list) and len(attribute_id)==1:
					attribute_id = attribute_id[0]
	out = {}
	product_info = {}
	# code inserted by shankar on 21-04-2020 for Product Price rule
	if not customer_id and frappe.request.cookies.get('customer_id'):
		customer_id = unquote(frappe.request.cookies.get('customer_id'))
	if check_domain('b2b'):
		role = frappe.get_roles(frappe.session.user)
		roles = ','.join('"{0}"'.format(r) for r in role)
		query = '''SELECT price FROM `tabProduct Pricing Rule` WHERE parent="{product}" AND parentfield="pricing_rule" AND role IN ({roles}) ORDER BY creation DESC'''.format(roles=roles,product=product.name)
		product_pricing_rule = frappe.db.sql('''{query}'''.format(query=query),as_dict=1)
		if product_pricing_rule:
			product.price = product_pricing_rule[0].price
	if frappe.db.get_value('Product', product.name):
		product_info = frappe._dict(name=product.name, business=product.restaurant, price=product.price)
	elif frappe.db.get_value('Service', product.name):
		product_info = frappe._dict(name=product.name, business=product.business, price=product.price)
	discounts_list = get_product_discount_rule(product_info, qty, website_type, product_array)
	currency_name = get_settings_value_from_domain('Catalog Settings', 'default_currency')
	currency = frappe.db.get_value('Currency', currency_name, 'symbol')
	allowed_discount = None
	# frappe.log_error(discounts_list, "discounts_list")
	if discounts_list:
		for discount in discounts_list:
			allow = True
			product_attribute_json = []
			if discount.product_attribute_json: product_attribute_json = json.loads(discount.product_attribute_json)
			if discount.min_qty > 0 and cint(qty) < cint(discount.min_qty):
				allow = False
			if discount.max_qty > 0 and cint(qty) > cint(discount.max_qty):
				allow = False
			# if flt(discount.requirements) > 0:
			# 	allow = False
			
			

			if allow:
				if discount.limitations != 'Unlimited':
					if discount.limitations == 'N times only':
						if int(discount.limitation_count) <= int(discount.history):
							allow = False
					else:
						if customer_id:
							# usage_history = frappe.db.sql('''select count(*) from `tabDiscount Usage History` where parent = %(parent)s and parenttype = "Discounts" and customer = %(customer)s''', {'customer': customer_id, 'parent': discount.name})
							from ecommerce_business_store.ecommerce_business_store.doctype.discounts.discounts import get_usage_history
							history = get_usage_history(discount)
							usage_history = list(filter(lambda x: x.customer == customer_id, history))
							#by siva

							if usage_history:
								if len(usage_history) >= int(discount.limitation_count):
									allow = False
			if allow:
				allowed_discount = discount
				if not flt(discount.requirements) > 0:
					if discount.price_or_product_discount == 'Price':
						if discount.percent_or_amount == 'Discount Percentage':
							discount_amt = ((flt(rate) if rate else flt(product.price)) * flt(discount.discount_percentage) / 100)
						else:
							discount_amt = discount.discount_amount
						out['discount_amount'] = flt(discount_amt)
						out['rate'] = (flt(rate) if rate else flt(product.price)) - flt(discount_amt)
						out['total'] = flt(out['rate']) * cint(qty)
					elif discount.price_or_product_discount == 'Product':
						if discount.same_product:
							dis_list=[]
							out['free_item'] = product.name
							out['free_qty'] = discount.free_qty
							out['same_product'] = 1
							item_name, price, route, business = frappe.db.get_value('Product', product.name, ['item', 'price', 'route', 'restaurant'])
							item_info = {
							'free_item': product.name,
							'price' : price,
							'free_qty': discount.free_qty
							}
							if attribute_id:
								html = ''
								options = frappe.db.sql('''select o.price_adjustment, o.option_value, p.attribute from `tabProduct Attribute Option` o left join `tabProduct Attribute Mapping` p on p.name = o.attribute_id where o.name=%(name)s and o.parent=%(parent)s''',{'name': attribute_id, 'parent': product.name},as_dict=1)
								if options:
									html += '<div class="cart-attributes"><span class="attr-title">'+options[0].attribute+' </span> : <span>'+options[0].option_value+'</span></div>'
									price = float(price) + float(options[0].price_adjustment)
								item_info['price'] = price
								item_info['attribute_ids'] = attribute_id
								item_info['attribute_description'] = html
							dis_list.append(item_info)
							out['products_list'] = dis_list
						else:
							# out['free_item'] = discount.free_product
							dis_list = []
							discount.non_free = frappe.db.sql('''select product, product_attribute, qty, product_attribute_json, discount_type, discount_amount, discount_percentage from `tabDiscount Applied Product` where parent = %(parent)s and (discount_type="Discount Percentage" or discount_type="Discount Amount")''', {'parent': discount.name}, as_dict=1)
							
							for disc in discount.non_free:
								if disc.product==product.name:
									item_name, price, route, business = frappe.db.get_value('Product', disc.product, ['item', 'price', 'route', 'restaurant'])
									all_attr = frappe.db.sql('''select (ifnull(o.price_adjustment,0)+ifnull(pdt.price,0)) as rate, o.option_value, p.attribute , o.name as optionid, p.name as attributeid, p.parent from `tabProduct Attribute Option` o left join `tabProduct Attribute Mapping` p on p.name = o.attribute_id left join `tabProduct` pdt on pdt.name=p.parent where o.parent=%(parent)s''',{'parent': disc.product},as_dict=1)
									attr_items = json.loads(disc.product_attribute_json)
									discount_item = {}
									
									if len(attr_items)>0:
										for attr in attr_items:
											attr_name = attr['name'].split('-')
											attribute_ids = attr_name[1]
											# html = ''
											options = frappe.db.sql('''select o.price_adjustment, o.option_value, p.attribute from `tabProduct Attribute Option` o left join `tabProduct Attribute Mapping` p on p.name = o.attribute_id where o.name=%(name)s and o.parent=%(parent)s''',{'name': attribute_ids, 'parent': disc.product},as_dict=1)
											if options:
												# html += '<div class="cart-attributes"><span class="attr-title">'+options[0].attribute+' </span> : <span>'+options[0].option_value+'</span></div>'
												price = float(price) + float(options[0].price_adjustment)
											# nonfree_items = list(filter(lambda x: x.get('product') == nonfree.product and x.get('attribute_ids').replace('\n','') == attribute_ids, cart_items))
											if disc.product==product.name and attribute_ids==attribute_id:
												# fr += "len :----------\n"
												discount_item = disc
												discount_item["rate"]=price
												allow = True
												break	
											
									else:
										
										if all_attr:
											min_attr = min(all_attr, key=lambda x: x.rate)
											# if attribute_id:
											# 	if min_attr and min_attr.optionid==attribute_id:
											if min_attr:
												price = float(min_attr.rate)
												discount_item = min_attr
												discount_item["rate"]=price

										else:
											discount_item = disc
											discount_item["rate"]=price
									
									if discount_item:
										if disc.discount_type == 'Discount Percentage':
											discount_amt = (flt(discount_item.rate) * flt(disc.discount_percentage) / 100)
										else:
											discount_amt = discount_item.discount_amount
										# out['free_item'] = product.name
										out['discount_amount'] = flt(discount_amt)* cint(disc.qty)
										out['rate'] = flt(discount_item.rate) - flt(discount_amt)
										out['total'] = flt(out['rate']) * cint(disc.qty)
										
							discount.free_items = frappe.db.sql('''select product, product_attribute, qty, product_attribute_json, discount_type, discount_amount, discount_percentage from `tabDiscount Applied Product` where parent = %(parent)s and (discount_type!="Discount Percentage" and discount_type!="Discount Amount")''', {'parent': discount.name}, as_dict=1)
							if discount.free_items and len(discount.free_items) > 0:
								for disc in discount.free_items:
									item_name, price, route, business = frappe.db.get_value('Product', disc.product, ['item', 'price', 'route', 'restaurant'])
									item_info = {
									'free_item': disc.product,
									# 'attribute_ids': attributes,
									'free_qty': disc.qty
									}
									all_attr = frappe.db.sql('''select (ifnull(o.price_adjustment,0)+ifnull(pdt.price,0)) as rate, o.option_value, p.attribute , o.name as optionid, p.name as attributeid from `tabProduct Attribute Option` o left join `tabProduct Attribute Mapping` p on p.name = o.attribute_id left join `tabProduct` pdt on pdt.name=p.parent where o.parent=%(parent)s''',{'parent': disc.product},as_dict=1)
									attr_items = json.loads(disc.product_attribute_json)
									if len(attr_items)>0:
										for attr in attr_items:
											attr_name = attr['name'].split('-')
											attribute_ids = attr_name[1]
											html = ''
											options = frappe.db.sql('''select o.price_adjustment, o.option_value, p.attribute from `tabProduct Attribute Option` o left join `tabProduct Attribute Mapping` p on p.name = o.attribute_id where o.name=%(name)s and o.parent=%(parent)s''',{'name': attribute_ids, 'parent': disc.product},as_dict=1)
											if options:
												html += '<div class="cart-attributes"><span class="attr-title">'+options[0].attribute+' </span> : <span>'+options[0].option_value+'</span></div>'
												price = float(price) + float(options[0].price_adjustment)
											item_info['price'] = price
											item_info['attribute_ids'] = attribute_ids
											item_info['attribute_description'] = html
											dis_list.append(item_info)
									else:
										
										if all_attr:
											min_attr = min(all_attr, key=lambda x: x.rate)
											if min_attr:
												html = ''
												options = frappe.db.sql('''select o.price_adjustment, o.option_value, p.attribute from `tabProduct Attribute Option` o left join `tabProduct Attribute Mapping` p on p.name = o.attribute_id where o.name=%(name)s and o.parent=%(parent)s''',{'name': min_attr.optionid, 'parent': disc.product},as_dict=1)
												if options:
													html += '<div class="cart-attributes"><span class="attr-title">'+options[0].attribute+' </span> : <span>'+options[0].option_value+'</span></div>'
													price = float(price) + float(options[0].price_adjustment)
												item_info['price'] = price
												item_info['attribute_ids'] = min_attr.optionid
												item_info['attribute_description'] = html
										dis_list.append(item_info)
								out['same_product'] = 0
								out['products_list'] = dis_list
								out['free_item'] = 1
						# out['free_qty'] = discount.free_qty
						out['min_qty'] = discount.min_qty
				break

		if not allowed_discount and len(discounts_list) > 0:
			allowed_discount = discounts_list[0]
		if allowed_discount:
			req_data = ''
			if flt(allowed_discount.requirements) == 1:
				requirement = frappe.db.sql('''select discount_requirement, items_list, min_amount, max_amount from `tabDiscount Requirements` where parent = %(parent)s''', {'parent': allowed_discount.name}, as_dict=1)
				if requirement and requirement[0].discount_requirement == "Specific Shipping Method":
					items_list = json.loads(requirement[0].items_list)
					req_data = ' on {0}'.format(items_list[0].get('item_name'))
			if allowed_discount.price_or_product_discount == 'Price':			
				if allowed_discount.percent_or_amount == 'Discount Percentage':
					if allowed_discount.min_qty > 1:
						out['discount_label'] = 'Buy {0} Get {1}% off {2}'.format(allowed_discount.min_qty,allowed_discount.discount_percentage, req_data)
					else:
						out['discount_label'] = '{0}% Off {1}'.format(allowed_discount.discount_percentage, req_data)
				else:
					if allowed_discount.min_qty > 1:
						out['discount_label'] = 'Buy {0} Get Flat {1}{2} off {3}'.format(allowed_discount.min_qty,currency,allowed_discount.discount_amount, req_data)
					else:
						out['discount_label'] = 'Flat {0}{1} Off {2}'.format(currency, allowed_discount.discount_amount, req_data)
			elif allowed_discount.price_or_product_discount == 'Product':
				if allowed_discount.same_product:
					out['discount_label'] = 'Buy {0} Get {1} Free {2}'.format(allowed_discount.min_qty, allowed_discount.free_qty, req_data)
				else:
					item = None
					if allowed_discount.free_product:
						item = frappe.db.get_value('Product', allowed_discount.free_product, 'item')
					else:
						
						if(allowed_discount.get("free_items")):
							item = str(allowed_discount.get("free_items")[0].qty)+" Item"
					if item:	
						out['discount_label'] = 'Buy {0} Get {1} Free {2}'.format(allowed_discount.min_qty, item, req_data)
			elif allowed_discount.price_or_product_discount == 'Cashback':
				qty_txt = ''
				if allowed_discount.min_qty > 1:
					qty_txt = 'Buy {0} and Get '.format(allowed_discount.min_qty)
				if allowed_discount.cashback_type == 'Percentage':
					out['discount_label'] = '{0}{1}% Cashback {2}'.format(qty_txt, format_value(allowed_discount.cashback_percentage), req_data)
				else:
					out['discount_label'] = '{0}Flat {1} Cashback {2}'.format(qty_txt, fmt_money(allowed_discount.cashback_amount), req_data)
			out['discount_rule'] = allowed_discount.name

	return out

def get_product_discount_rule(product, qty, website_type=None, product_array=None):
	if not product_array:
		product_array = '""'
	today_date = get_today_date(replace=True)
	query = '''SELECT d.*, dp.product_attribute_json,
		ifnull((SELECT count(*) from `tabDiscount Requirements` dr where dr.parent=d.name and parenttype = "Discounts"), 0) as requirements,
		ifnull((SELECT count(*) from `tabDiscount Usage History` dh where dh.parent=d.name and parenttype = "Discounts"), 0) as history 
		from `tabDiscounts`
		d left join `tabDiscount Products`
		dp on d.name = dp.parent left join `tabDiscount Categories`
		dc on d.name = dc.parent left join `tabDiscount Business`
		db on d.name = db.parent left join `tabDiscount Service`
		ds on d.name = ds.parent left join `tabDiscount Applied Product`
		dat on d.name = ds.parent left join `tabDiscount Author`
		dpb on d.name = ds.parent left join `tabDiscount Publisher`
		dap on d.name = dap.parent where (
		    case when start_date is not null then start_date <= "{today}"
		    else 1 = 1 end) and (
		    case when end_date is not null then end_date >= "{today}"
		    else 1 = 1 end) and ((
		    case when d.discount_type = 'Assigned to Products'
		    then dp.items = "{item}"
		    when d.discount_type = 'Assigned to Service'
		    then ds.service = "{item}"
		    when d.discount_type = 'Assigned to Categories'
		    then dc.category in ({category}) 
		    when d.discount_type = 'Assigned to Business'
		    then db.business = "{business}"
		    when d.discount_type = 'Assigned to Authors'
		    then dat.author = "{author}"
		    when d.discount_type = 'Assigned to Publishers'
		    then dpb.publisher = "{publisher}"
		    else 1 = 1 end) or (
		    case when d.discount_type = 'Assigned to Products'
		    then dp.items in ({product_array}) and dap.product in ({product_array})
		    else 1 = 1 end)) and d.discount_type not in ("Assigned to Sub Total", "Assigned to Delivery Charges") 
		    and (case when (d.website_type <> "Marketplace" and d.business is not null and d.business <> "") then d.business = "{business}" else 1 = 1 end) 
		    and (case when (d.website_type is not null and d.website_type <> "") then d.website_type = "{web_type}" else 1 = 1 end) and (d.requires_coupon_code=0 or d.requires_coupon_code is null)
		order by priority desc'''.format(qty=qty,
			item=product.name,
			business=product.business,
			web_type=website_type,
			product_array=product_array,
			category=get_product_categories(product.name),
			author=product.author,
			publisher=product.publisher,
			today=getdate(today_date))
	rule = frappe.db.sql(query, as_dict=1)
	if rule:
		for discount in rule:
			if discount.discount_type == "Assigned to Categories" and discount.price_or_product_discount == "Price":
				categories = get_product_categories(product.name)
				discount_categories = frappe.db.sql(''' SELECT discount_value FROM `tabDiscount Categories` WHERE  category in ({category}) AND parent="{discount_id}" '''.format(category=categories,discount_id=discount.name),as_dict=1)
				if discount_categories:
					for x in discount_categories:
						if x.discount_value:
							if flt(x.discount_value)>0:
								frappe.log_error(x.discount_value,"x.discount_value")
								if discount.percent_or_amount == "Discount Percentage":
									discount.discount_percentage = flt(x.discount_value)
								else:
									discount.discount_amount = flt(x.discount_value)
				else:
					rule.remove(discount)
		return rule
