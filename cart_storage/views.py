from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from .models import Cart, CartItem
from product.models import Product
from django.contrib import messages


# Create your views here.
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if product.quantity <= 0:
        messages.error(request, f"Sorry, {product.name} is out of stock.")
        next_url = request.POST.get('next') or request.GET.get('next') or request.META.get('HTTP_REFERER')
        if not next_url:
            next_url = 'ecommerce'
        return redirect(next_url)

    cart = Cart.get_cart(request)

    item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        item.quantity += 1
    item.save()

    next_url = request.POST.get('next') or request.GET.get('next') or request.META.get('HTTP_REFERER')
    if not next_url:
        next_url = 'ecommerce'
    return redirect(next_url)


def cart_view(request):
    cart = Cart.get_cart(request)
    total = Decimal('0')
    for item in cart.items.select_related('product').all():
        total += Decimal(item.subtotal)

    context = {
        'cart': cart,
        'items': cart.items.all(),
        'total': total,
    }
    return render(request, 'cart.html', context)


def update_cart(request, item_id):
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        cart = Cart.get_cart(request)
        item = get_object_or_404(CartItem, id=item_id, cart=cart)
        if quantity <= 0:
            item.delete()
        else:
            item.quantity = quantity
            item.save()
    return redirect('cart')


def remove_from_cart(request, item_id):
    cart = Cart.get_cart(request)
    item = get_object_or_404(CartItem, id=item_id, cart=cart)
    item.delete()
    return redirect('cart')

