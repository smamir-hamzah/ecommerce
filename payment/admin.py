from django.contrib import admin
from . models import *
# Register your models here.
class paymentAdmin(admin.ModelAdmin):
    list_display = ('email','tran_id','amount','status','created_at')
    search_fields = ('tran_id','email','amount')
    list_filter = ('email',)

admin.site.register(Payment,paymentAdmin)