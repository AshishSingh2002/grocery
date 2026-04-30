from django.contrib import admin
from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'quantity', 'sold_quantity', 'stock_left')
    list_editable = ('quantity', 'sold_quantity')
    search_fields = ('name',)
    ordering = ('name',)

    @admin.display(description='Items left')
    def stock_left(self, obj):
        return obj.stock_left
