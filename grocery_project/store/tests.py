# from decimal import Decimal

# from django.test import TestCase
# from django.urls import reverse
# from django.contrib.auth.models import User

# from .models import CartItem, Order, Payment, Product


# class BuyProductTests(TestCase):
#     def test_buy_product_uses_selected_quantity(self):
#         product = Product.objects.create(name='Water Bottel', quantity=8, sold_quantity=2)

#         response = self.client.post(
#             reverse('buy_product', args=[product.id]),
#             {'quantity': '3'},
#         )

#         product.refresh_from_db()
#         self.assertRedirects(response, reverse('product_list'))
#         self.assertEqual(product.sold_quantity, 5)

#     def test_buy_product_does_not_buy_more_than_available_stock(self):
#         product = Product.objects.create(name='Potato', quantity=5, sold_quantity=3)

#         self.client.post(
#             reverse('buy_product', args=[product.id]),
#             {'quantity': '10'},
#         )

#         product.refresh_from_db()
#         self.assertEqual(product.sold_quantity, 5)

#     def test_buy_product_defaults_invalid_quantity_to_one(self):
#         product = Product.objects.create(name='Tomato', quantity=4)

#         self.client.post(
#             reverse('buy_product', args=[product.id]),
#             {'quantity': 'not-a-number'},
#         )

#         product.refresh_from_db()
#         self.assertEqual(product.sold_quantity, 1)

#     def test_buy_product_does_not_change_stock_on_get(self):
#         product = Product.objects.create(name='Dates', quantity=4)

#         self.client.get(reverse('buy_product', args=[product.id]))

#         product.refresh_from_db()
#         self.assertEqual(product.sold_quantity, 0)

#     def test_ajax_buy_product_returns_updated_stock(self):
#         product = Product.objects.create(name='Eggplant', quantity=6, sold_quantity=1)

#         response = self.client.post(
#             reverse('buy_product', args=[product.id]),
#             {'quantity': '2'},
#             HTTP_X_REQUESTED_WITH='XMLHttpRequest',
#         )

#         product.refresh_from_db()
#         self.assertEqual(response.status_code, 200)
#         self.assertEqual(response.json(), {
#             'id': product.id,
#             'total_quantity': 6,
#             'sold_quantity': 3,
#             'stock_left': 3,
#             'in_stock': True,
#         })
#         self.assertEqual(product.sold_quantity, 3)


# class CartCheckoutTests(TestCase):
#     def setUp(self):
#         self.user = User.objects.create_user(username='customer', password='strong-pass-123')
#         self.product = Product.objects.create(
#             name='Milk',
#             category=Product.CATEGORY_DAIRY,
#             quantity=10,
#             price='32.00',
#             unit='500 ml',
#         )

#     def test_user_can_add_product_to_cart(self):
#         self.client.force_login(self.user)

#         response = self.client.post(
#             reverse('add_to_cart', args=[self.product.id]),
#             {'quantity': '2'},
#         )

#         self.assertRedirects(response, reverse('product_list'))
#         cart_item = CartItem.objects.get(cart__user=self.user, product=self.product)
#         self.assertEqual(cart_item.quantity, 2)

#     def test_cart_quantity_does_not_exceed_stock(self):
#         self.client.force_login(self.user)

#         self.client.post(
#             reverse('add_to_cart', args=[self.product.id]),
#             {'quantity': '50'},
#         )

#         cart_item = CartItem.objects.get(cart__user=self.user, product=self.product)
#         self.assertEqual(cart_item.quantity, self.product.stock_left)

#     def test_checkout_creates_order_payment_and_reduces_stock(self):
#         self.client.force_login(self.user)
#         self.client.post(
#             reverse('add_to_cart', args=[self.product.id]),
#             {'quantity': '3'},
#         )

#         response = self.client.post(reverse('checkout'), {
#             'full_name': 'Customer One',
#             'email': 'customer@example.com',
#             'phone': '9999999999',
#             'address': '123 Market Road',
#             'city': 'Patna',
#             'pincode': '800001',
#             'payment_method': Order.PAYMENT_UPI,
#         })

#         order = Order.objects.get(user=self.user)
#         self.assertRedirects(response, reverse('order_success', args=[order.id]))
#         self.assertEqual(order.total_amount, Decimal('96.00'))
#         self.assertEqual(order.items.get().quantity, 3)
#         self.assertEqual(order.payment.status, Payment.STATUS_PAID)
#         self.assertTrue(order.payment.transaction_id.startswith('DEMO-'))
#         self.assertFalse(CartItem.objects.filter(cart__user=self.user).exists())

#         self.product.refresh_from_db()
#         self.assertEqual(self.product.sold_quantity, 3)

#     def test_cash_on_delivery_payment_is_pending(self):
#         self.client.force_login(self.user)
#         self.client.post(
#             reverse('add_to_cart', args=[self.product.id]),
#             {'quantity': '1'},
#         )

#         self.client.post(reverse('checkout'), {
#             'full_name': 'Customer One',
#             'email': 'customer@example.com',
#             'phone': '9999999999',
#             'address': '123 Market Road',
#             'city': 'Patna',
#             'pincode': '800001',
#             'payment_method': Order.PAYMENT_COD,
#         })

#         payment = Payment.objects.get(order__user=self.user)
#         self.assertEqual(payment.status, Payment.STATUS_PENDING)
#         self.assertEqual(payment.transaction_id, '')
