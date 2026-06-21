from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
import random
from urllib.parse import quote
from django.urls import reverse
from user_data.models import CustomUser
from singup_log.views import send_email_now
from .task import resend_otp


def opt_verify(request):
    email = request.session.get('opt_verify')
    if not email:
        messages.error(request, 'Session expired')
        return redirect('singup')
    if request.method == 'POST':
        user_otp = request.POST.get('otp')
        user = CustomUser.objects.get(email=email)

        if str(user.otp) == str(user_otp):
            if not user.otp_created_at or timezone.now() > user.otp_created_at + timedelta(minutes=3):
                messages.error(
                    request,
                    'OTP has expired. Please request a new OTP'
                )
                return redirect('opt_verify')
            user.is_verified = True
            user.otp = None
            user.otp_created_at = None
            user.save()
            messages.success(
                request,
                'Account verified successfully'
            )
            auth_next = request.session.get('auth_next')
            if auth_next:
                return redirect(f"{reverse('login_view')}?next={quote(auth_next)}")
            return redirect('login_view')
        else:
            messages.error(request, 'Invalid OTP')

    return render(request, 'opt_verify.html')


