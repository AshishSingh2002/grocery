from django.contrib import admin

from .models import Cart, CartItem, Order, OrderItem, Payment, Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'unit', 'quantity', 'sold_quantity', 'stock_left', 'is_active')
    list_editable = ('price', 'quantity', 'sold_quantity', 'is_active')
    list_filter = ('category', 'is_active')
    search_fields = ('name', 'description')
    ordering = ('category', 'name')

    @admin.display(description='Items left')
    def stock_left(self, obj):
        return obj.stock_left


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = ('line_total',)

    @admin.display(description='Line total')
    def line_total(self, obj):
        return obj.total_price


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'total_items', 'subtotal', 'created_at')
    search_fields = ('user__username', 'user__email')
    inlines = [CartItemInline]


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('line_total',)

    @admin.display(description='Line total')
    def line_total(self, obj):
        return obj.total_price


class PaymentInline(admin.StackedInline):
    model = Payment
    extra = 0
    max_num = 1


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'full_name', 'phone', 'payment_method', 'status', 'total_amount', 'created_at')
    list_filter = ('status', 'payment_method', 'created_at')
    search_fields = ('id', 'user__username', 'full_name', 'phone', 'email')
    readonly_fields = ('created_at', 'updated_at')
    inlines = [OrderItemInline, PaymentInline]


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('order', 'mode', 'amount', 'status', 'transaction_id', 'created_at')
    list_filter = ('mode', 'status', 'created_at')
    search_fields = ('order__id', 'transaction_id', 'order__user__username')
