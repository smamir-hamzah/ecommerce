from decimal import Decimal

def cart_context(request):
    if request.user.is_authenticated:
        from cart_storage.models import Cart
        cart, _ = Cart.objects.get_or_create(user=request.user)
        items = cart.items.select_related('product').all()
        cart_total_quantity = sum(item.quantity for item in items)
        cart_total_amount = sum(Decimal(item.product.price) * item.quantity for item in items)
        return {
            'cart_total_quantity': cart_total_quantity,
            'cart_total_amount': cart_total_amount,
            'cart_items': items,
        }
    return {
        'cart_total_quantity': 0,
        'cart_total_amount': Decimal('0'),
        'cart_items': [],
    }
