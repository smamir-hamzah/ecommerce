from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.urls import reverse
import random
import uuid
from sslcommerz_lib import SSLCOMMERZ
from .models import Payment
from product.models import Product, OrderItem, Order
from .task import send_payment_email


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
        'cus_phone': user.phone or '01700000000',
        'cus_add1': user.address or 'Default Address',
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
    if response.get('status') == 'SUCCESS' and response.get('GatewayPageURL'):
        return redirect(response['GatewayPageURL'])

    payment.status = 'cancelled'
    payment.save()
    order.status = 'cancelled'
    order.save()
    messages.error(request, 'Payment gateway unavailable. Please try again later.')
    return redirect('product_details', slug=slug)



##### Payment Status Views ############################################
@csrf_exempt
def pysuccess(request):
    payment = None
    if request.method == 'POST':

        tran_id = request.POST.get('tran_id')

        payment = Payment.objects.get(
            tran_id=tran_id
        )

        payment.status = 'success'
        payment.save()

        # Handle Cart Checkout vs Single Product Purchase
        if tran_id and tran_id.startswith('ORD-'):
            try:
                parts = tran_id.split('-')
                order_id = int(parts[1])
                from product.models import Order, CartItem
                
                order = Order.objects.get(id=order_id)
                order.status = 'paid'
                order.save()

                # Decrement stock quantities for all items in the order
                for item in order.items.all():
                    if item.product.quantity >= item.quantity:
                        item.product.quantity -= item.quantity
                    else:
                        item.product.quantity = 0
                    item.product.save()

                # Clear user's cart
                CartItem.objects.filter(cart__user=order.user).delete()
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Error handling success callback for order checkout: {e}")
        else:
            # Decrement product quantity if product exists
            from product.models import Product
            try:
                product = Product.objects.get(name=payment.product_name)
                if product.quantity > 0:
                    product.quantity -= 1
                    product.save()
            except Product.DoesNotExist:
                pass  # Product not found, skip inventory update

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


@csrf_exempt
def pyfail(request):
    payment = None
    if request.method == 'POST':
        tran_id = request.POST.get('tran_id')
        payment = Payment.objects.get(
            tran_id=tran_id
        )
        payment.status = 'fail'
        payment.save()

        # Update Order status if this is a cart checkout
        if tran_id and tran_id.startswith('ORD-'):
            try:
                parts = tran_id.split('-')
                order_id = int(parts[1])
                from product.models import Order
                order = Order.objects.get(id=order_id)
                order.status = 'cancelled'
                order.save()
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Error handling failure callback for order checkout: {e}")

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


@csrf_exempt
def pycancle(request):
    payment = None
    if request.method == 'POST':

        tran_id = request.POST.get('tran_id')

        payment = Payment.objects.get(
            tran_id=tran_id
        )
        payment.status = 'cancelled'
        payment.save()

        # Update Order status if this is a cart checkout
        if tran_id and tran_id.startswith('ORD-'):
            try:
                parts = tran_id.split('-')
                order_id = int(parts[1])
                from product.models import Order
                order = Order.objects.get(id=order_id)
                order.status = 'cancelled'
                order.save()
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Error handling cancel callback for order checkout: {e}")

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
