from django.contrib import admin
from .models import Category,Subcategory,Product


class SubcategoryInline(admin.TabularInline):
    model = Subcategory
    extra = 1 

class ProductInline(admin.TabularInline):
    model = Product
    extra = 1

class CategoryAdmin(admin.ModelAdmin):
    inlines = [SubcategoryInline]
    list_display = ('name',)
    search_fields = ('name',)

class SubcategoryAdmin(admin.ModelAdmin):
    inlines = []
    list_display = ('name','category')
    search_fields = ('name',)
    list_filter = ('category',)

class ProductAdmin(admin.ModelAdmin):
    inlines = []
    list_display = ('name','price','quantity','image')
    search_fields = ('name','price')

    

admin.site.register(Category,CategoryAdmin)
admin.site.register(Subcategory,SubcategoryAdmin)
admin.site.register(Product,ProductAdmin)



