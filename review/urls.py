from django.urls import path
from .views import review, order_history

urlpatterns = [
    path('product/<int:product_id>/', review, name='review'),
    path('orders/history/', order_history, name='order_history'),
]
