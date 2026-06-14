from django.contrib import admin
from .models import  CustomUser,About_us,Contact




admin.site.register(CustomUser)
admin.site.register(About_us)
admin.site.register(Contact)




admin.site.site_header = "E-commerce Admin"
admin.site.site_title = "E-commerce Admin Portal"
admin.site.index_title = "Welcome to E-commerce Admin Portal"   