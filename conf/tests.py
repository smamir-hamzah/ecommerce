from django.test import SimpleTestCase
from django.urls import resolve, reverse

from product.views import ecommerce


class ProjectRoutingTests(SimpleTestCase):
    def test_storefront_is_the_root_route(self):
        self.assertEqual(reverse('ecommerce'), '/')
        self.assertEqual(resolve('/').func, ecommerce)
        self.assertEqual(resolve('/product/').func, ecommerce)

    def test_cart_routes_do_not_repeat_the_cart_prefix(self):
        self.assertEqual(reverse('cart'), '/cart/')
        self.assertEqual(reverse('add_to_cart', args=[1]), '/cart/add/1/')
