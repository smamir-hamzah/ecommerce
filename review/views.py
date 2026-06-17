from django.shortcuts import render, get_object_or_404, redirect
from product.models import Product
from django.contrib.auth.decorators import login_required
from cart_storage.models import Order, OrderItem
from .models import Review

REVIEWABLE_ORDER_STATUSES = ('paid', 'processing', 'shipped', 'delivered')

def can_user_review(request, product_id):
    user = request.user
    if not user.is_authenticated:
        return False
    return OrderItem.objects.filter(
        order__user=user,
        product_id=product_id,
        order__status__in=REVIEWABLE_ORDER_STATUSES,
    ).exists()

@login_required
def review(request,product_id):
    product = get_object_or_404(Product, id=product_id)
    existing_review = Review.objects.filter(user=request.user, product=product).first()
    if not (can_user_review(request, product_id) or existing_review):
        return redirect('product_details', slug=product.slug)

    if request.method == 'POST':
        rating = request.POST.get('rating')
        comment = request.POST.get('comment')
        if existing_review:
            existing_review.rating = rating
            existing_review.comment = comment
            existing_review.save()
        else:
            if not OrderItem.objects.filter(
                order__user=request.user,
                product=product,
                order__status__in=REVIEWABLE_ORDER_STATUSES,
            ).exists():
                return redirect('product_details', slug=product.slug)
            Review.objects.create(
                user=request.user,
                product=product,
                rating=rating,
                comment=comment
            )
        return redirect('product_details', slug=product.slug)

    return render(request, 'review.html', {
        'product': product,
        'review': existing_review,
    })

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items__product').order_by('-created_at')
    reviewed_product_ids = set(Review.objects.filter(user=request.user).values_list('product_id', flat=True))

    for order in orders:
        order.reviewable = order.status in REVIEWABLE_ORDER_STATUSES
        for item in order.items.all():
            item.product_reviewed = item.product.id in reviewed_product_ids
            item.can_review = order.reviewable and not item.product_reviewed

    return render(request, 'orders_history.html', {'orders': orders})