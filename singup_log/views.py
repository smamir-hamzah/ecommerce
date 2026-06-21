
from django.shortcuts import render, redirect
from user_data.models import CustomUser
from django.contrib import messages
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone
from urllib.parse import quote
import random
from .task import send_email_now


def singup(request):
    next_url = (request.GET.get('next') or request.session.get('auth_next')) or None
    if next_url:
        request.session['auth_next'] = next_url

    if request.method == 'POST':
        name = request.POST.get('name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        next_url = (request.POST.get('next') or request.session.get('auth_next')) or None

        if next_url:
            request.session['auth_next'] = next_url

        if password != confirm_password:
            return render(request, 'singup.html', {
                'error': 'passwords do not match',
                'next': next_url,
            })

        otp = random.randint(100000, 999999)

        user = CustomUser.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=name,
            otp=otp,
            is_verified=False
        )
        user.otp_created_at = timezone.now()
        user.save()

        try:
            send_email_now(email, username, otp)
            messages.success(request, 'Account created - check your email')
            request.session['opt_verify'] = email
            return redirect('opt_verify')
        except Exception as e:
            user.delete()
            messages.error(request, f'fail to send otp : {str(e)}')
            return redirect('singup')

    return render(request, 'singup.html', {'next': next_url})



