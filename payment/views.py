from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from product.models import Product
from cart_storage.models import CartItem, Order, OrderItem
from django.views.decorators.csrf import csrf_exempt
from sslcommerz_lib import SSLCOMMERZ
from .task import send_payment_email
from django.utils import timezone
from django.contrib import messages
from django.urls import reverse
from decimal import Decimal
from .models import Payment
import random
import uuid


def _send_payment_notification(*args, **kwargs):
    """Run the payment email task asynchronously when broker is available, otherwise execute it inline."""
    try:
        send_payment_email.apply_async(args=args, kwargs=kwargs, ignore_result=True)
    except Exception:
        send_payment_email.run(*args, **kwargs)


def _restore_user_session(request, payment):
    """Re-authenticate after SSLCommerz redirect (cross-site POST does not send session cookie)."""
    if request.user.is_authenticated or not payment or not payment.order_id:
        return
    login(request, payment.order.user, backend='django.contrib.auth.backends.ModelBackend')


@login_required
def buy_now(request, slug):
    product = get_object_or_404(Product, slug=slug)
    user = request.user
    tran_id = f"BUY-{product.id}-{random.randint(100000, 999999)}"

    order = Order.objects.create(
        user=user,
        total_amount=Decimal(product.price),
        status='pending'
    )

    OrderItem.objects.create(
        order=order,
        product=product,
        quantity=1,
        price=Decimal(product.price)
    )

    payment = Payment.objects.create(
        order=order,
        email=user.email,
        user_name=f"{user.first_name} {user.last_name}".strip() or user.username,
        phone=getattr(user, 'phone', '') or '01700000000',
        address=getattr(user, 'address', '') or 'Default Address',
        city='Dhaka',
        country='Bangladesh',
        product_name=product.name,
        amount=Decimal(product.price),
        tran_id=tran_id,
        invoice_id=f'INV-{uuid.uuid4().hex[:8].upper()}',
        status='pending',
    )

    settings_data = {
        'store_id': 'cozem6a05bed6a1478',
        'store_pass': 'cozem6a05bed6a1478@ssl',
        'issandbox': True
    }

    sslcommez = SSLCOMMERZ(settings_data)

    post_body = {
        'total_amount': float(product.price),
        'currency': 'BDT',
        'tran_id': tran_id,
        'success_url': request.build_absolute_uri(reverse('pysuccess')),
        'fail_url': request.build_absolute_uri(reverse('pyfail')),
        'cancel_url': request.build_absolute_uri(reverse('pycancle')),
        'time_date': timezone.now().strftime('%Y-%m-%d %H:%M:%S'),
        'emi_option': 0,
        'cus_name': f"{user.first_name} {user.last_name}".strip() or user.username,
        'cus_email': user.email,
        'cus_phone': user.phone,
        'cus_add1': user.address,
        'cus_city': 'Dhaka',
        'cus_country': 'Bangladesh',
        'shipping_method': 'NO',
        'multi_card_name': '',
        'num_of_item': 1,
        'product_name': product.name,
        'product_category': product.subcategory.name,
        'product_profile': 'general',
    }
    response = sslcommez.createSession(post_body)
    if isinstance(response, dict) and response.get('status') == 'SUCCESS' and response.get('GatewayPageURL'):
        return redirect(response['GatewayPageURL'])
    payment.status = 'cancelled'
    payment.save()
    order.status = 'cancelled'
    order.save()
    messages.error(request, 'Payment gateway unavailable. Please try again later.')
    return redirect('product_details', slug=slug)



                ##### Payment Status ##########
@csrf_exempt
def pysuccess(request):
    payment = None
    if request.method == 'POST':
        tran_id = request.POST.get('tran_id')
        payment = Payment.objects.select_related('order__user').get(tran_id=tran_id)

        payment.status = 'success'
        payment.save()

        if payment.order:
            order = payment.order
            order.status = 'paid'
            order.save()

            for item in order.items.select_related('product').all():
                product = item.product
                product.quantity = max(0, product.quantity - item.quantity)
                product.save()

            if tran_id and tran_id.startswith('ORD-'):
                CartItem.objects.filter(cart__user=order.user).delete()

        _restore_user_session(request, payment)

        _send_payment_notification(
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


@csrf_exempt
def pyfail(request):
    payment = None
    if request.method == 'POST':
        tran_id = request.POST.get('tran_id')
        payment = Payment.objects.select_related('order__user').get(tran_id=tran_id)
        payment.status = 'fail'
        payment.save()

        if payment.order:
            payment.order.status = 'cancelled'
            payment.order.save()

        _restore_user_session(request, payment)
        _send_payment_notification(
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


@csrf_exempt
def pycancle(request):
    payment = None
    if request.method == 'POST':
        tran_id = request.POST.get('tran_id')
        payment = Payment.objects.select_related('order__user').get(tran_id=tran_id)
        payment.status = 'cancelled'
        payment.save()

        if payment.order:
            payment.order.status = 'cancelled'
            payment.order.save()

        _restore_user_session(request, payment)
        _send_payment_notification(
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
