
from django.urls import path
from .views import product_details, subcategory_products


urlpatterns = [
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
