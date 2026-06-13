from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings

@shared_task
def send_email_now (email,username,otp):
    subject = 'Your OTP for Account Verification'
    message = f'''
        Hello {username},
        Your One-Time verificaton code: 
        {otp} '''
    from_email = settings.EMAIL_HOST_USER
    recipient_list = [email]
    send_mail(subject,message, from_email,recipient_list)