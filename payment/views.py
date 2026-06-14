from django.shortcuts import render, redirect
from django.utils import timezone
import random
import uuid
from sslcommerz_lib import SSLCOMMERZ 
from django.views.decorators.csrf import csrf_exempt
from django.urls import reverse
from .models import Payment
from product.models import Product
from .task import send_payment_email



def buy_now(request,slug):
        product = Product.objects.get(
            slug=slug
        )
        user = request.user
        tran_id = random.randint(
            100000,
            999999
        )
        Payment.objects.create(
             email = user.email,
             user_name = user.first_name,
             phone = user.phone,
             address = user.address,
             city = "Dhaka",
             country = "Bangladesh",
             product_name = product.name,
             amount = product.price,
             tran_id = tran_id,
             invoice_id = f'INV-{uuid.uuid4().hex[:8].upper()}',
             status = 'pending',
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
            'success_url': request.build_absolute_uri(reverse('pysuccess')),
            'fail_url': request.build_absolute_uri(reverse('pyfail')),
            'cancel_url': request.build_absolute_uri(reverse('pycancle')),
            'time_date' : timezone.now().strftime('%Y-%m-%d %H:%M:%S'),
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



##### Payment Status Views ############################################
@csrf_exempt
def pysuccess(request):
    if request.method == 'POST':

        tran_id = request.POST.get('tran_id')

        payment = Payment.objects.get(
            tran_id=tran_id
        )

        payment.status = 'success'
        payment.save()

        send_payment_email(
            payment.email,
            payment.time,
            payment.tran_id,
            payment.user_name,
            payment.phone,
            payment.address,
            payment.city,
            payment.country,
            payment.product_name,
            payment.amount,
            'success',
            payment.invoice_id
        )

        return render(request, 'pysuccess.html', {'payment': payment})

    return render(request, 'pysuccess.html')


@csrf_exempt
def pyfail(request):
    if request.method == 'POST':
        tran_id = request.POST.get('tran_id')
        payment = Payment.objects.get(
            tran_id=tran_id
        )
        payment.status = 'fail'
        payment.save()
        send_payment_email(
            payment.email,
            payment.time,
            payment.tran_id,
            payment.user_name,
            payment.phone,
            payment.address,
            payment.city,
            payment.country,
            payment.product_name,
            payment.amount,
            'failed',
            payment.invoice_id
        )
        return render(request, 'pyfail.html', {'payment': payment})
    return render(request, 'pyfail.html')


@csrf_exempt
def pycancle(request):
    if request.method == 'POST':

        tran_id = request.POST.get('tran_id')

        payment = Payment.objects.get(
            tran_id=tran_id
        )
        payment.status = 'cancelled'
        payment.save()
        send_payment_email(
            payment.email,
            payment.time,
            payment.tran_id,
            payment.user_name,
            payment.phone,
            payment.address,
            payment.city,
            payment.country,
            payment.product_name,
            payment.amount,
            'cancelled',
            payment.invoice_id
        )
        return render(request, 'pycancle.html', {'payment': payment})
    return render(request, 'pycancle.html')
