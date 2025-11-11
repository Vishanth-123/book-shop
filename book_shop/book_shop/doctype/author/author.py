# -*- coding: utf-8 -*-
# Copyright (c) 2019, sivaranjani and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe.utils import flt
from frappe.website.website_generator import WebsiteGenerator
from ecommerce_business_store.ecommerce_business_store.api import get_product_price,get_conditions_sort
from ecommerce_business_store.utils.setup import get_settings_from_domain



class Author(WebsiteGenerator):
	def validate(self):
		self.make_route()

	def make_route(self):
		if self.route:
			if self.route!='':
				check_exist = frappe.get_list('Author', fields=["author_name"] , filters={"route": self.route,"name":('!=',self.name)})
				if len(check_exist)>0:
					self.route = self.scrub(self.author_name)+"-"+str(len(check_exist))
			else:
				self.route = ''
				self.route = self.scrub(self.author_name)
		else:
			self.route = ''
			self.route = self.scrub(self.author_name)
		
	def get_context(self, context):
		context.author_name=self
		page_no = frappe.form_dict.page
		if not page_no:
			page_no = 1
		min_price=frappe.form_dict.min
		max_price=frappe.form_dict.max
		sort=frappe.form_dict.sort
		rating=frappe.form_dict.rating
		context.minPrice=min_price
		context.maxPrice=max_price
		context.sort=sort
		context.rating=rating
		context.page_no = page_no
		attr=[]
		if not sort:
			catalog_settings=get_settings_from_domain('Catalog Settings')
			sort=get_sorted_columns(catalog_settings.default_product_sort_order)			
			context.sort=sort
		for x in frappe.form_dict:
			if x!='sort' and x!='min' and x!='max' and x!='rating':
				attr.append({'attribute':x,'value':frappe.form_dict[x]})				
		if attr:
			context.attribute=attr
		context.products=get_author_based_products(self.name,brands=None,sort_by=sort,rating=rating,min_price=min_price,max_price=max_price,attributes=attr,page_no=page_no) 
		context.product_count = 0
		catalog_settings=get_settings_from_domain('Catalog Settings')

		if catalog_settings.enable_pagination:
			products_count = get_author_products_count(self.name)
			context.product_count = products_count[0].count


@frappe.whitelist(allow_guest=True)
def get_author_based_products(author,brands=None,sort_by=None,page_no=1,page_size=None,rating=None,min_price=None,max_price=None,attributes=None,as_html=None):
	catalog_settings=get_settings_from_domain('Catalog Settings')
	page_size=catalog_settings.no_of_records_per_page
	sort_order=get_sorted_columns(catalog_settings.default_product_sort_order)
	if sort_by:
		sort_order=sort_by
	category_products=get_sorted_author_products(author=author,brands=None,sort_by=sort_by,page_no=page_no,page_size=page_size,ratings=rating,min_price=min_price,max_price=max_price,attributes=attributes)	
	if category_products:
		for x in category_products:
			price_details = get_product_price(x)
			product_price = x.price
			if price_details:
				if price_details.get('discount_amount'):
					product_price = price_details.get('rate')
				x.discount_rule = price_details.get('discount_rule')
				x.discount_label = price_details.get('discount_label')
			if x.price!=product_price:
				x.old_price=x.price
				x.price=product_price
				x.discount_percentage=int(round((((flt(x.old_price)-x.price)/x.old_price)*100),0))
			if not x.product_image:
				x.product_image="/assets/cmswebsite/images/no-img-120.jpg"
			product_attributes=frappe.db.get_all("Product Attribute Mapping",fields=['product_attribute,is_required,control_type,display_order','name'],filters={'parent':x.name},order_by='display_order',limit_page_length=50)
			if len(product_attributes)>0:
				for attribute in product_attributes:
					attribute.options=frappe.db.get_all("Product Attribute Option",fields=['option_value,price_adjustment,display_order','name'],filters={'parent':x.name,'attribute':attribute.product_attribute},order_by='display_order',limit_page_length=50)
				x.have_attribute=1
				x.product_attributes=product_attributes
			else:
				x.have_attribute=0
				x.product_attributes=product_attributes
			if not x.product_brand:
				x.product_brand=""
			if x.tax_category:
				tax_template=frappe.get_doc('Product Tax Template',x.tax_category)
				x.tax_template=tax_template
		if as_html:
			if catalog_settings.product_boxes:
				file_name=frappe.db.get_value('Product Box',catalog_settings.product_boxes,'route')
				template=frappe.get_template(file_name)
				currency=frappe.cache().hget('currency','symbol')
				return template.render({"products": category_products,"currency":currency,"catalog_settings":catalog_settings})				

	return category_products

# Created By Suguna on 17/08/19
@frappe.whitelist(allow_guest=True)
def get_sorted_author_products(author,brands,sort_by,page_no,page_size,ratings,min_price,max_price,attributes):
	brands=None
	condition,sort=get_conditions_sort(brands=None,ratings=ratings,sort_by=sort_by,min_price=min_price,max_price=max_price,attributes=None)
	query="select p.item,p.price,p.old_price,p.short_description,p.tax_category,p.full_description,p.sku,p.name,p.route,p.inventory_method,p.stock,p.minimum_order_qty,p.maximum_order_qty,p.disable_add_to_cart_button,a.author_name,a.route as author_route,pb.publisher_name,pb.route as publisher_route ,(select list_image from `tabProduct Image` where parent=p.name order by is_primary desc limit 1) as product_image from `tabProduct` p left join `tabAuthor` a on a.name=p.author left join `tabPublisher` pb on pb.name=p.publisher where p.is_Active=1 and p.status='Approved' and a.name in('%s') %s %s limit %d,%d"%(author,condition,sort,(int(page_no)-1)*int(page_size),int(page_size))
	result=frappe.db.sql(query,as_dict=True)
	return result
@frappe.whitelist(allow_guest=True)
def get_author_products_count(author):
	return frappe.db.sql(''' SELECT count(name) as count FROM `tabProduct` WHERE status = "Approved" and is_active =1 and author = %(author)s ''',{"author":author},as_dict=1)

@frappe.whitelist(allow_guest=True)
def get_sorted_columns(sort_by):
	switcher = {
		"Relevance": "relevance",
		"Name: A to Z": "name_asc",
		"Name: Z to A": "name_desc",
		"Price: Low to High": "price_asc",
		"Price: High to Low": "price_desc",
		"Newest Arrivals": "creation desc",
		"Date: Oldest first": "creation asc"	 
	}
	return switcher.get(sort_by, "Invalid value")