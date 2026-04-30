from django.test import TestCase
from django.urls import reverse

from .models import Product


class BuyProductTests(TestCase):
    def test_buy_product_uses_selected_quantity(self):
        product = Product.objects.create(name='Water Bottel', quantity=8, sold_quantity=2)

        response = self.client.post(
            reverse('buy_product', args=[product.id]),
            {'quantity': '3'},
        )

        product.refresh_from_db()
        self.assertRedirects(response, reverse('product_list'))
        self.assertEqual(product.sold_quantity, 5)

    def test_buy_product_does_not_buy_more_than_available_stock(self):
        product = Product.objects.create(name='Potato', quantity=5, sold_quantity=3)

        self.client.post(
            reverse('buy_product', args=[product.id]),
            {'quantity': '10'},
        )

        product.refresh_from_db()
        self.assertEqual(product.sold_quantity, 5)

    def test_buy_product_defaults_invalid_quantity_to_one(self):
        product = Product.objects.create(name='Tomato', quantity=4)

        self.client.post(
            reverse('buy_product', args=[product.id]),
            {'quantity': 'not-a-number'},
        )

        product.refresh_from_db()
        self.assertEqual(product.sold_quantity, 1)

    def test_buy_product_does_not_change_stock_on_get(self):
        product = Product.objects.create(name='Dates', quantity=4)

        self.client.get(reverse('buy_product', args=[product.id]))

        product.refresh_from_db()
        self.assertEqual(product.sold_quantity, 0)

    def test_ajax_buy_product_returns_updated_stock(self):
        product = Product.objects.create(name='Eggplant', quantity=6, sold_quantity=1)

        response = self.client.post(
            reverse('buy_product', args=[product.id]),
            {'quantity': '2'},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )

        product.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            'id': product.id,
            'total_quantity': 6,
            'sold_quantity': 3,
            'stock_left': 3,
            'in_stock': True,
        })
        self.assertEqual(product.sold_quantity, 3)
