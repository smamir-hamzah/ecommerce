from django.shortcuts import render,get_object_or_404,redirect
from django.contrib.auth.decorators import login_required
from celery import shared_task
from django.contrib import messages
from payment.models import Payment
from sslcommerz_lib import SSLCOMMERZ
from django.utils import timezone
from cart_storage.models import Cart
from cart_storage.models import Order,OrderItem
from decimal import Decimal
from django.urls import reverse
import random
import uuid

@login_required
def checkout(request):
    cart = Cart.get_cart(request)
    cart_items = cart.items.select_related('product').all()
    if not cart_items.exists():
        return redirect('cart')

    total = Decimal("0")
    for item in cart_items:
        total += Decimal(item.subtotal)

    context = {
        'cart_items': cart_items,
        'total': total,
        'user': request.user,
    }
    return render(request, 'checkout.html', context)


@login_required
def process_payment(request):
    """Process payment - redirects to SSLCommerz gateway"""
    cart = Cart.get_cart(request)
    cart_items = cart.items.select_related('product').all()
    if not cart_items.exists():
        messages.error(request, "Your cart is empty")
        return redirect('cart')

    total = Decimal("0")
    for item in cart_items:
        total += Decimal(item.subtotal)

    order = Order.objects.create(
        user=request.user,
        total_amount=total,
        status='pending'
    )

    for item in cart_items:
        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            price=item.product.price
        )

    tran_id = f"ORD-{order.id}-{random.randint(100000, 999999)}"
    product_names = ", ".join([f"{item.product.name} ({item.quantity})" for item in cart_items])[:250]
    user = request.user

    payment = Payment.objects.create(
        order=order,
        email=user.email,
        user_name=f"{user.first_name} {user.last_name}".strip() or user.username,
        phone=user.phone or "01700000000",
        address=user.address or "Default Address",
        city="Dhaka",
        country="Bangladesh",
        product_name=product_names,
        amount=total,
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
        'total_amount': float(total),
        'currency': "BDT",
        'tran_id': tran_id,
        'success_url': request.build_absolute_uri(reverse('pysuccess')),
        'fail_url': request.build_absolute_uri(reverse('pyfail')),
        'cancel_url': request.build_absolute_uri(reverse('pycancle')),
        'time_date': timezone.now().strftime('%Y-%m-%d %H:%M:%S'),
        'emi_option': 0,
        'cus_name': f"{user.first_name} {user.last_name}".strip() or user.username,
        'cus_email': user.email,
        'cus_phone': user.phone or "01700000000",
        'cus_add1': user.address or "Default Address",
        'cus_city': "Dhaka",
        'cus_country': "Bangladesh",
        'shipping_method': "NO",
        'multi_card_name': "",
        'num_of_item': cart_items.count(),
        'product_name': product_names,
        'product_category': "General",
        'product_profile': "general",
    }

    response = sslcommez.createSession(post_body)

    if isinstance(response, dict) and response.get('status') == 'SUCCESS' and response.get('GatewayPageURL'):
        return redirect(response['GatewayPageURL'])

    payment.status = 'cancelled'
    payment.save()
    order.status = 'cancelled'
    order.save()
    messages.error(request, "Payment gateway unavailable. Please try again later.")
    return redirect('checkout')
