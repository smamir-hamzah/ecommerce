from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils import timezone
import random
from user_data.models import CustomUser
from singup_log.views import send_email_now

@shared_task
def resend_otp(request):
    email = request.session.get('opt_verify')
    if not email:
        messages.error(request, 'Session expired')
        return redirect('singup')

    user = CustomUser.objects.get(email=email)
    otp = random.randint(100000, 999999)
    user.otp = otp
    user.otp_created_at = timezone.now()
    user.save()
    send_email_now(
        user.email,
        user.username,
        otp
    )
    messages.success(request, 'New OTP sent successfully')

    return redirect('opt_verify')
