from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Avg
from .models import Category, Product, Subcategory
from cart_storage.models import Cart, CartItem, Order, OrderItem
from review.models import Review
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


def product_details(request, slug):
    product = get_object_or_404(Product, slug=slug)
    reviews = product.reviews.select_related('user').order_by('-created_at')
    average_rating = reviews.aggregate(avg_rating=Avg('rating'))['avg_rating']
    reviewable_statuses = ('paid', 'processing', 'shipped', 'delivered')
    if request.user.is_authenticated:
        existing_review = Review.objects.filter(user=request.user, product=product).first()
        can_review = OrderItem.objects.filter(
            order__user=request.user,
            product=product,
            order__status__in=reviewable_statuses,
        ).exists() and existing_review is None
        can_edit_review = existing_review is not None
    else:
        existing_review = None
        can_review = False
        can_edit_review = False

    context = {
        'product': product,
        'reviews': reviews,
        'average_rating': average_rating,
        'can_review': can_review,
        'can_edit_review': can_edit_review,
    }
    return render(request, 'product_details.html', context)