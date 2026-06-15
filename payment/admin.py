from django.contrib import admin
from . models import *
# Register your models here.
class paymentAdmin(admin.ModelAdmin):
    list_display = ('user_name','email','phone','address','city','country','tran_id','amount','status','created_at')
    search_fields = ('tran_id','email','amount')
    list_filter = ('email',)
    queryset = Payment.objects.all().order_by('-created_at')

admin.site.register(Payment,paymentAdmin)