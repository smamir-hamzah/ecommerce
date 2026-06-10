from django.db import models

# Create your models here.
class Payment(models.Model):
    email = models.EmailField(max_length=255)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    tran_id = models.CharField(max_length=100)
    status = models.CharField(max_length=20)
    created_at= models.DateField(auto_now=True)
    invoice_id = models.CharField(max_length=100, unique=True, blank=True, null=True)

    def __str__(self):
        return self.tran_id
    