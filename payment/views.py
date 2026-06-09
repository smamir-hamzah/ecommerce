from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.core.mail import send_mail
import random
from django.conf import settings
from sslcommerz_lib import SSLCOMMERZ 
from django.views.decorators.csrf import csrf_exempt
from django.urls import reverse
from .models import Payment
from product.models import Product




def buy_now(request,slug):
         
        print(request.user.email)
        
        product = Product.objects.get(
            slug=slug
        )
        user = request.user
        request.session['payment_email'] = user.email

        tran_id = random.randint(
            100000,
            999999
        )

        settings_data = {
            'store_id':'cozem6a05bed6a1478',
            'store_pass':'cozem6a05bed6a1478@ssl',
            'issandbox': True
        }

        sslcommez = SSLCOMMERZ(settings_data)

        post_body = {
            'total_amount' : product.price,
            'currency' : "BDT",
            'tran_id' : tran_id,

            'success_url' :request.build_absolute_uri(reverse('pysuccess')) + f'?email={user.email}',

            'fail_url' : request.build_absolute_uri(reverse('pyfail')),

            'cancel_url' : request.build_absolute_uri(reverse('pycancle')),

            'emi_option' : 0,
            'cus_name' : user.first_name,
            'cus_email' : user.email,
            'cus_phone' : user.phone,
            'cus_add1' : user.address,
            'cus_city' : "Dhaka",
            'cus_country' : "Bangladesh",
            'shipping_method' : "NO",
            'multi_card_name' : "",
            'num_of_item' : 1,
            'product_name' : product.name,
            'product_category' : product.subcategory.name,
            'product_profile' : "general",
        }

        response = sslcommez.createSession(post_body)

        return redirect(response['GatewayPageURL'])




def send_payment_email(email, tran_id, amount, status):

    from_email = settings.EMAIL_HOST_USER
    recipient_list = [email]

    if status == 'success':
        subject = 'Payment Successfully Processed'
        message = f'Transaction ID: {tran_id}\nAmount Paid: {amount} BDT'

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
    
    print(subject)
    print(from_email)
    print(message)
    print(recipient_list)
    print(subject)
    print(from_email)
    print(message)
    print(recipient_list)
    


    

@csrf_exempt
def pysuccess(request):
    email = request.GET.get('email')
    if request.method == 'POST':
        tran_id = request.POST.get('tran_id')
        amount = request.POST.get('amount')
        Payment.objects.create(
            email = email,
            amount = amount,
            tran_id = tran_id,
            status = 'success',
        )
        
        print(email)
        print(tran_id)
        print(amount)
        
        send_payment_email(email, tran_id, amount, status='success')

    return render(request, 'pysuccess.html')



@csrf_exempt
def pyfail(request):
    email = request.session.get('payment_email')
    if request.method == 'POST':
        tran_id = request.POST.get('tran_id')
        amount = request.POST.get('amount')

        Payment.objects.create(
            email = email,
            amount = amount,
            tran_id = tran_id,
            status = 'fail'
            
        )
        send_payment_email(email, tran_id, amount, status='fail')  
    return render(request, 'pyfail.html')


@csrf_exempt
def pycancle(request):
    if request.method == 'POST':
        email = request.POST.get('cus_email')
        tran_id = request.POST.get('tran_id')
        amount = request.POST.get('amount')
        send_payment_email(email, tran_id, amount, status='cancel')  # ← must be here
    return render(request, 'pycancle.html')
