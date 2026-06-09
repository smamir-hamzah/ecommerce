
from django.urls import path ,include
from .views import *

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
    path(
        'about/',
        about_us,
        name='about_us'
    ),
    path(
        'contact/',
        contact_us,
        name='contact_us'
    ),

]
