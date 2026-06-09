from django.db import models
from django.contrib.auth.models import AbstractUser


class CustomUser(AbstractUser):
    otp = models.CharField(max_length=6,
    blank=True,null= True)
    otp_created_at = models.DateTimeField(null=True,blank=True)
    is_verified = models.BooleanField(default=False)
    is_customer = models.BooleanField(default=True)
    phone = models.CharField(max_length=20 , blank = True,null= True)
    profile_image = models.ImageField(
        upload_to='profile/',
        blank= True,
        null= True
    )
    address = models.TextField(blank=True,null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now= True)

    def __str__(self):
        return self.username