from django.db import models
from django.core.exceptions import ValidationError

from django.contrib.auth.models import User

class Product(models.Model):
    name = models.CharField(max_length=100)
    quantity = models.PositiveIntegerField(verbose_name='Total quantity')
    sold_quantity = models.PositiveIntegerField(default=0)

    @property
    def stock_left(self):
        return max(self.quantity - self.sold_quantity, 0)

    def clean(self):
        if self.sold_quantity > self.quantity:
            raise ValidationError({
                'sold_quantity': 'Sold quantity cannot be greater than total quantity.'
            })

    def __str__(self):
        return self.name


