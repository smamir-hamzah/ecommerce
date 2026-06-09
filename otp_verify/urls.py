from django.urls import path
from .views import opt_verify, resend_otp

urlpatterns = [
    path('', opt_verify, name='opt_verify'),
    path('resend/', resend_otp, name='resend_otp'),
]
