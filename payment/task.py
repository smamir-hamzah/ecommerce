from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings

@shared_task
def send_payment_email(email, tran_id, amount, status ,invoice_id=None):

    from_email = settings.EMAIL_HOST_USER
    recipient_list = [email]

    if status == 'success':
        subject = 'Payment Successfully Processed'
        message = f'Transaction ID: {tran_id}\nAmount Paid: {amount} BDT\nInvoice ID: {invoice_id}\nThank you for your purchase! Your payment was successful.'

    elif status == 'fail':
        subject = 'Payment Failed'
        message = f'Transaction ID: {tran_id}\nAmount: {amount} BDT\nPlease try again.'

    else:
        subject = 'Payment Cancelled'
        message = f'Transaction ID: {tran_id}\nAmount: {amount} BDT\nPayment was cancelled.'

    send_mail(
    subject,
    message,
    from_email,
    recipient_list,
    fail_silently=False
)