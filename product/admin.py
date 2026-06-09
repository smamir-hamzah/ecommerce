from django.contrib import admin

from product.views import contact_us
from .models import Category,Subcategory,Product,About_us,Contact


class SubcategoryInline(admin.TabularInline):
    model = Subcategory
    extra = 1 

class ProductInline(admin.TabularInline):
    model = Product
    extra = 1

class CategoryAdmin(admin.ModelAdmin):
    inlines = [SubcategoryInline]

class SubcategoryAdmin(admin.ModelAdmin):
    inlines = [ProductInline]

class ProductAdmin(admin.ModelAdmin):
    inlines = []

admin.site.register(Category,CategoryAdmin)
admin.site.register(Subcategory,SubcategoryAdmin)
admin.site.register(Product)
admin.site.register(About_us)
admin.site.register(Contact)

admin.site.site_header = "E-commerce Admin"
admin.site.site_title = "E-commerce Admin Portal"
admin.site.index_title = "Welcome to E-commerce Admin Portal"   
