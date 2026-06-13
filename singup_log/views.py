
from django.shortcuts import render
from django.shortcuts import render,redirect
from user_data.models import CustomUser
from django.contrib import messages
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone
import random


def singup (request):
    if request.method == 'POST':
        name = request.POST.get('name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
    
    
        if password != confirm_password:
            return render(request,'singup.html',{
                'error': 'passwords do not match'
            })
            
        otp = random.randint(100000,999999)

        user = CustomUser.objects.create_user(
            username = username,
            email = email,
            password = password,
            first_name = name,
            otp = otp,
            is_verified = False

        )
        user.otp_created_at = timezone.now()
        user.save()
        
        try:
            send_email_now(email,username,otp)
            messages.success(request,'Account created - cheek you email')
            request.session['opt_verify'] = email
            return redirect('opt_verify')
        except Exception as e :
            user.delete()
            messages.error(request,f'fail to send otp : {str(e)}')

        
        return redirect('singup')

    return render(request,'singup.html')



def send_email_now (email,username,otp):
    subject = 'Your OTP for Account Verification'
    message = f'''
        Hello {username},
        Your One-Time verificaton code: 
        {otp} '''
    from_email = settings.EMAIL_HOST_USER
    recipient_list = [email]
    send_mail(subject,message, from_email,recipient_list)