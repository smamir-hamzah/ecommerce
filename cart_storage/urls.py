from django.urls import path
from cart_storage.task import checkout, process_payment
from .views import add_to_cart, cart_view, update_cart, remove_from_cart

urlpatterns = [
    path('', cart_view, name='cart'),
    path('cart/add/<int:product_id>/', add_to_cart, name='add_to_cart'),
    path('cart/update/<int:item_id>/', update_cart, name='update_cart'),
    path('cart/remove/<int:item_id>/', remove_from_cart, name='remove_from_cart'),
    path('checkout/', checkout, name='checkout'),
    path('checkout/process/', process_payment, name='process_payment'),
]
