
from django.urls import path ,include
from .views import ecommerce,product_details,subcategory_products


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
    )
]
