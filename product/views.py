from django.template import context
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Category,Product,Subcategory , Cart,CartItem,Order,OrderItem
from django.core.cache import cache
import time
from decimal import Decimal
import random
import uuid
from django.utils import timezone
from django.urls import reverse
from sslcommerz_lib import SSLCOMMERZ
from payment.models import Payment
from django.contrib import messages


@login_required
def ecommerce(request):
    cahached_categories = cache.get('categories')
    if cahached_categories is not None:
        categories = cahached_categories
    else:
        categories = Category.objects.prefetch_related('subcategories__products')
        cache.set('categories', categories, 60 * 1)  

    context = {
        'categories' : categories
    }
    return render (
        request,
        'ecommerce.html',
        context,
    )

@login_required
def subcategory_products(request, slug):
    sart_time = time.time() 
    subcategory = get_object_or_404(Subcategory, slug=slug)
    
    cache_key = f'subcategory_{slug}_products'
    cached_products = cache.get(cache_key)
    if cached_products is not None:
        products = cached_products
    else:
        products = subcategory.products.all()
        cache.set(cache_key, products, 60 * 1)  

    end_time = time.time()
    print(f"subcategory_products view took {end_time - sart_time} seconds")

    context = {
        'subcategory': subcategory,
        'products': products,
    }
    return render(request, 'subcategory_products.html', context)

@login_required
def product_details(request , slug):

    product = get_object_or_404(Product,slug=slug)
    context = {
        'product':product
    }
    return render(request,'product_details.html',context)


@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if product.quantity <= 0:
  
        messages.error(request, f"Sorry, {product.name} is out of stock.")
        next_url = request.POST.get('next') or request.GET.get('next') or request.META.get('HTTP_REFERER')
        if not next_url:
            next_url = 'ecommerce'
        return redirect(next_url)

    cart, _ = Cart.objects.get_or_create(user=request.user)

    item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        item.quantity += 1
    item.save()
    next_url = request.POST.get('next') or request.GET.get('next') or request.META.get('HTTP_REFERER')
    if not next_url:
        next_url = 'ecommerce'
    return redirect(next_url)


@login_required
def cart_view(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    total = Decimal('0')
    for item in cart.items.select_related('product').all():
        total += Decimal(item.subtotal)

    context = {
        'cart': cart,
        'items': cart.items.all(),
        'total': total,
    }
    return render(request, 'cart.html', context)


@login_required
def update_cart(request, item_id):
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        if quantity <= 0:
            item.delete()
        else:
            item.quantity = quantity
            item.save()
    return redirect('cart')


@login_required
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    item.delete()
    return redirect('cart')



from decimal import Decimal

@login_required
def checkout(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.items.select_related('product').all()
    if not cart_items.exists():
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

    if response.get('status') == 'SUCCESS' and response.get('GatewayPageURL'):
        return redirect(response['GatewayPageURL'])

    payment.status = 'cancelled'
    payment.save()
    order.status = 'cancelled'
    order.save()
    messages.error(request, "Payment gateway unavailable. Please try again later.")
    return redirect('cart')



