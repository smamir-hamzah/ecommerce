
from django.urls import path ,include
from .views import add_to_cart, cart_view, update_cart, remove_from_cart, checkout,ecommerce,product_details,subcategory_products


urlpatterns = [
    path(
        '',
        ecommerce,
        name='ecommerce'
    ),
    path(
        'product_details/<slug:slug>/',
        product_details,
        name='product_details'
    ),
    path(
        'subcategory/<slug:slug>/',
        subcategory_products,
        name='subcategory_products'
    ),
    path('cart/', cart_view, name='cart'),
    path('cart/add/<int:product_id>/', add_to_cart, name='add_to_cart'),
    path('cart/update/<int:item_id>/', update_cart, name='update_cart'),
    path('cart/remove/<int:item_id>/', remove_from_cart, name='remove_from_cart'),
    path('checkout/', checkout, name='checkout'),



]
