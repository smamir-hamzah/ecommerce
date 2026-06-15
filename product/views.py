from django.template import context
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Category,Product,Subcategory
from cart_storage.models import Cart,CartItem,Order,OrderItem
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