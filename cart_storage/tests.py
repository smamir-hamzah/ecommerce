from unittest.mock import patch

from django.test import TestCase, override_settings
from django.urls import reverse

from cart_storage.models import Cart, CartItem, Order
from payment.models import Payment
from product.models import Category, Product, Subcategory
from user_data.models import CustomUser


@override_settings(SESSION_ENGINE='django.contrib.sessions.backends.db')
class ProcessPaymentTests(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username='customer',
            email='customer@example.com',
            password='password',
        )
        category = Category.objects.create(name='Clothing')
        subcategory = Subcategory.objects.create(category=category, name='Shirts')
        product = Product.objects.create(
            subcategory=subcategory,
            name='T-shirt',
            description='Cotton T-shirt',
            price=500,
            quantity=5,
        )
        cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=cart, product=product, quantity=1)

    @patch('cart_storage.task.SSLCOMMERZ.createSession', return_value=None)
    def test_none_gateway_response_cancels_order_and_returns_to_checkout(self, create_session):
        self.client.force_login(self.user)

        response = self.client.post(reverse('process_payment'))

        self.assertRedirects(response, reverse('checkout'), fetch_redirect_response=False)
        self.assertEqual(Order.objects.get().status, 'cancelled')
        self.assertEqual(Payment.objects.get().status, 'cancelled')
        create_session.assert_called_once()
