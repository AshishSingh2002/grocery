from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Product(models.Model):
    CATEGORY_FRUITS = 'fruits'
    CATEGORY_VEGETABLES = 'vegetables'
    CATEGORY_DAIRY = 'dairy'
    CATEGORY_BAKERY = 'bakery'
    CATEGORY_PANTRY = 'pantry'
    CATEGORY_PULSES = 'pulses'
    CATEGORY_SNACKS = 'snacks'
    CATEGORY_BEVERAGES = 'beverages'
    CATEGORY_HOUSEHOLD = 'household'
    CATEGORY_PERSONAL = 'personal'

    CATEGORY_CHOICES = [
        (CATEGORY_FRUITS, 'Fruits'),
        (CATEGORY_VEGETABLES, 'Vegetables'),
        (CATEGORY_DAIRY, 'Dairy & Eggs'),
        (CATEGORY_BAKERY, 'Bakery'),
        (CATEGORY_PANTRY, 'Pantry Staples'),
        (CATEGORY_PULSES, 'Rice & Pulses'),
        (CATEGORY_SNACKS, 'Snacks'),
        (CATEGORY_BEVERAGES, 'Beverages'),
        (CATEGORY_HOUSEHOLD, 'Household'),
        (CATEGORY_PERSONAL, 'Personal Care'),
    ]

    name = models.CharField(max_length=100)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default=CATEGORY_PANTRY)
    description = models.TextField(blank=True)
    price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
    )
    unit = models.CharField(max_length=40, default='piece')
    image_url = models.URLField(blank=True)
    quantity = models.PositiveIntegerField(verbose_name='Total quantity')
    sold_quantity = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    @property
    def stock_left(self):
        return max(self.quantity - self.sold_quantity, 0)

    @property
    def in_stock(self):
        return self.stock_left > 0

    def clean(self):
        if self.sold_quantity > self.quantity:
            raise ValidationError({
                'sold_quantity': 'Sold quantity cannot be greater than total quantity.'
            })

    def __str__(self):
        return self.name


class Cart(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(default=timezone.now)

    @property
    def total_items(self):
        return sum(item.quantity for item in self.items.all())

    @property
    def subtotal(self):
        return sum(item.total_price for item in self.items.select_related('product'))

    def __str__(self):
        return f'{self.user.username} cart'


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='cart_items')
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['cart', 'product'], name='unique_product_per_cart'),
        ]
        ordering = ['product__name']

    @property
    def total_price(self):
        return self.product.price * self.quantity

    def __str__(self):
        return f'{self.product.name} x {self.quantity}'


class Order(models.Model):
    STATUS_PLACED = 'placed'
    STATUS_PAID = 'paid'
    STATUS_PROCESSING = 'processing'
    STATUS_DELIVERED = 'delivered'
    STATUS_CANCELLED = 'cancelled'

    STATUS_CHOICES = [
        (STATUS_PLACED, 'Placed'),
        (STATUS_PAID, 'Paid'),
        (STATUS_PROCESSING, 'Processing'),
        (STATUS_DELIVERED, 'Delivered'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    PAYMENT_COD = 'cod'
    PAYMENT_UPI = 'upi'
    PAYMENT_CARD = 'card'
    PAYMENT_NET_BANKING = 'net_banking'

    PAYMENT_CHOICES = [
        (PAYMENT_COD, 'Cash on Delivery'),
        (PAYMENT_UPI, 'UPI'),
        (PAYMENT_CARD, 'Debit/Credit Card'),
        (PAYMENT_NET_BANKING, 'Net Banking'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders')
    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.TextField()
    city = models.CharField(max_length=80)
    pincode = models.CharField(max_length=12)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_CHOICES)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PLACED)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def total_items(self):
        return sum(item.quantity for item in self.items.all())

    def __str__(self):
        return f'Order #{self.id} - {self.user.username}'


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
    product_name = models.CharField(max_length=100)
    unit = models.CharField(max_length=40)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    @property
    def total_price(self):
        return self.unit_price * self.quantity

    def __str__(self):
        return f'{self.product_name} x {self.quantity}'


class Payment(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_PAID = 'paid'
    STATUS_FAILED = 'failed'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_PAID, 'Paid'),
        (STATUS_FAILED, 'Failed'),
    ]

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    mode = models.CharField(max_length=20, choices=Order.PAYMENT_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    transaction_id = models.CharField(max_length=40, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Payment for order #{self.order_id}'

