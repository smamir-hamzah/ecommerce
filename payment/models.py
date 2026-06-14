from django.db import models

# Create your models here.
class Payment(models.Model):
    email = models.EmailField(max_length=255)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    product_name = models.CharField(max_length=255, null=True, blank=True)
    user_name = models.CharField(max_length=255, null=True, blank=True)
    time = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    address = models.CharField(max_length=255, null=True, blank=True)
    city = models.CharField(max_length=100, null=True, blank=True)
    country = models.CharField(max_length=100, null=True, blank=True)
    tran_id = models.CharField(max_length=100)
    address = models.CharField(max_length=255,null=True, blank=True)
    status = models.CharField(max_length=20)
    created_at= models.DateField(auto_now=True)
    invoice_id = models.CharField(max_length=100, unique=True, blank=True, null=True)

    def __str__(self):
        return self.tran_id

