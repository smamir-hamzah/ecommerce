from django.contrib import admin
from .models import  CustomUser,About_us,Contact

class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'address','is_verified', 'is_customer','profile_image')
    search_fields = ('username', 'email')
    list_filter = ('is_verified', 'is_customer')


admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(About_us)
admin.site.register(Contact)




admin.site.site_header = "E-commerce Admin"
admin.site.site_title = "E-commerce Admin Portal"
admin.site.index_title = "Welcome to E-commerce Admin Portal"   