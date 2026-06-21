from decimal import Decimal

def cart_context(request):
    from cart_storage.models import Cart
    cart = Cart.get_cart(request)
    items = cart.items.select_related('product').all()
    cart_total_quantity = sum(item.quantity for item in items)
    cart_total_amount = sum(Decimal(item.product.price) * item.quantity for item in items)
    return {
        'cart_total_quantity': cart_total_quantity,
        'cart_total_amount': cart_total_amount,
        'cart_items': items,
    }
