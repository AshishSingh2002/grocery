from uuid import uuid4

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import F, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import CheckoutForm, RegisterForm
from .models import Cart, CartItem, Order, OrderItem, Payment, Product
from .product_images import get_product_image


def parse_quantity(raw_quantity, default=1):
    try:
        quantity = int(raw_quantity)
    except (TypeError, ValueError):
        quantity = default

    return max(quantity, 1)


def get_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


def get_cart_count(user):
    if not user.is_authenticated:
        return 0

    try:
        return user.cart.total_items
    except Cart.DoesNotExist:
        return 0


def base_context(request):
    return {
        'cart_count': get_cart_count(request.user),
    }


def safe_next_url(request, fallback_name='product_list'):
    next_url = request.POST.get('next') or request.GET.get('next') or request.META.get('HTTP_REFERER')
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return next_url
    return reverse(fallback_name)


def product_list(request):
    query = request.GET.get('q', '').strip()
    selected_category = request.GET.get('category', '').strip()
    active_products = Product.objects.filter(is_active=True)
    products = active_products.order_by('category', 'name')

    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))

    if selected_category:
        products = products.filter(category=selected_category)

    product_cards = [
        {
            'product': product,
            'image_url': get_product_image(product),
            'image_alt': f'{product.name} product image',
        }
        for product in products
    ]
    categories = [
        {
            'value': value,
            'label': label,
            'count': active_products.filter(category=value).count(),
        }
        for value, label in Product.CATEGORY_CHOICES
    ]

    context = {
        'product_cards': product_cards,
        'categories': categories,
        'query': query,
        'selected_category': selected_category,
        'product_count': active_products.count(),
        'in_stock_count': active_products.filter(sold_quantity__lt=F('quantity')).count(),
    }
    context.update(base_context(request))
    return render(request, 'store/index.html', context)


def register_view(request):
    if request.user.is_authenticated:
        return redirect('product_list')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Your account is ready. Start adding groceries to your cart.')
            return redirect('product_list')
    else:
        form = RegisterForm()

    context = {'form': form}
    context.update(base_context(request))
    return render(request, 'store/register.html', context)


def login_view(request):
    if request.user.is_authenticated:
        return redirect('product_list')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            messages.success(request, 'Welcome back. Your cart is ready.')
            return redirect(safe_next_url(request))
    else:
        form = AuthenticationForm(request)

    context = {
        'form': form,
        'next': request.GET.get('next', ''),
    }
    context.update(base_context(request))
    return render(request, 'store/login.html', context)


@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('product_list')


@require_POST
@login_required
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    quantity = parse_quantity(request.POST.get('quantity'))

    if not product.in_stock:
        messages.error(request, f'{product.name} is currently out of stock.')
        return redirect(safe_next_url(request))

    cart = get_cart(request.user)
    cart_item = CartItem.objects.filter(cart=cart, product=product).first()
    current_quantity = cart_item.quantity if cart_item else 0
    allowed_quantity = product.stock_left
    next_quantity = min(current_quantity + quantity, allowed_quantity)

    if next_quantity == current_quantity:
        messages.warning(request, f'Only {allowed_quantity} {product.unit} of {product.name} is available right now.')
    else:
        if cart_item:
            cart_item.quantity = next_quantity
            cart_item.save(update_fields=['quantity'])
        else:
            CartItem.objects.create(cart=cart, product=product, quantity=next_quantity)
        messages.success(request, f'{product.name} added to your cart.')

    return redirect(safe_next_url(request))


@login_required
def cart_view(request):
    cart = get_cart(request.user)
    cart_lines = []
    stock_issue = False

    for item in cart.items.select_related('product'):
        available = item.product.stock_left
        is_over_stock = item.quantity > available
        stock_issue = stock_issue or is_over_stock or not item.product.is_active
        cart_lines.append({
            'item': item,
            'available': available,
            'is_over_stock': is_over_stock,
            'line_total': item.total_price,
        })

    context = {
        'cart': cart,
        'cart_lines': cart_lines,
        'subtotal': sum(line['line_total'] for line in cart_lines),
        'stock_issue': stock_issue,
    }
    context.update(base_context(request))
    return render(request, 'store/cart.html', context)


@require_POST
@login_required
def update_cart_item(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    quantity = parse_quantity(request.POST.get('quantity'))

    if cart_item.product.stock_left <= 0 or not cart_item.product.is_active:
        product_name = cart_item.product.name
        cart_item.delete()
        messages.warning(request, f'{product_name} was removed because it is no longer available.')
        return redirect('cart')

    cart_item.quantity = min(quantity, cart_item.product.stock_left)
    cart_item.save(update_fields=['quantity'])
    messages.success(request, f'{cart_item.product.name} quantity updated.')
    return redirect('cart')


@require_POST
@login_required
def remove_cart_item(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    product_name = cart_item.product.name
    cart_item.delete()
    messages.success(request, f'{product_name} removed from your cart.')
    return redirect('cart')


def cart_has_stock_issues(cart):
    for item in cart.items.select_related('product'):
        if not item.product.is_active or item.quantity > item.product.stock_left:
            return True
    return False


@login_required
def checkout_view(request):
    cart = get_cart(request.user)
    cart_items = list(cart.items.select_related('product'))

    if not cart_items:
        messages.info(request, 'Your cart is empty. Add some groceries before checkout.')
        return redirect('product_list')

    if cart_has_stock_issues(cart):
        messages.warning(request, 'Please update your cart before checkout. Some items are no longer available in the selected quantity.')
        return redirect('cart')

    if request.method == 'POST':
        form = CheckoutForm(request.POST, user=request.user)
        if form.is_valid():
            try:
                order = create_order_from_cart(request.user, cart, form.cleaned_data)
            except ValueError as error:
                messages.error(request, str(error))
                return redirect('cart')
            messages.success(request, f'Order #{order.id} placed successfully.')
            return redirect('order_success', order_id=order.id)
    else:
        form = CheckoutForm(user=request.user)

    subtotal = sum(item.total_price for item in cart_items)
    context = {
        'form': form,
        'cart_items': cart_items,
        'subtotal': subtotal,
    }
    context.update(base_context(request))
    return render(request, 'store/checkout.html', context)


@transaction.atomic
def create_order_from_cart(user, cart, cleaned_data):
    items = list(cart.items.select_related('product'))
    total_amount = sum(item.total_price for item in items)
    payment_method = cleaned_data['payment_method']
    online_payment = payment_method != Order.PAYMENT_COD

    order = Order.objects.create(
        user=user,
        full_name=cleaned_data['full_name'],
        email=cleaned_data['email'],
        phone=cleaned_data['phone'],
        address=cleaned_data['address'],
        city=cleaned_data['city'],
        pincode=cleaned_data['pincode'],
        payment_method=payment_method,
        total_amount=total_amount,
        status=Order.STATUS_PAID if online_payment else Order.STATUS_PLACED,
    )

    for item in items:
        product = item.product
        if not product.is_active or item.quantity > product.stock_left:
            raise ValueError(f'{product.name} is no longer available in the selected quantity.')

        OrderItem.objects.create(
            order=order,
            product=product,
            product_name=product.name,
            unit=product.unit,
            unit_price=product.price,
            quantity=item.quantity,
        )
        product.sold_quantity += item.quantity
        product.save(update_fields=['sold_quantity'])

    Payment.objects.create(
        order=order,
        mode=payment_method,
        amount=total_amount,
        status=Payment.STATUS_PAID if online_payment else Payment.STATUS_PENDING,
        transaction_id=f'DEMO-{uuid4().hex[:10].upper()}' if online_payment else '',
        paid_at=timezone.now() if online_payment else None,
    )
    cart.items.all().delete()
    return order


@login_required
def order_success(request, order_id):
    order = get_object_or_404(
        Order.objects.select_related('payment').prefetch_related('items'),
        id=order_id,
        user=request.user,
    )
    context = {'order': order}
    context.update(base_context(request))
    return render(request, 'store/order_success.html', context)


@login_required
def order_history(request):
    orders = request.user.orders.prefetch_related('items', 'payment')
    context = {'orders': orders}
    context.update(base_context(request))
    return render(request, 'store/orders.html', context)


def buy_product(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if request.method == 'POST' and product.stock_left > 0:
        quantity = parse_quantity(request.POST.get('quantity'))
        quantity = min(quantity, product.stock_left)
        product.sold_quantity += quantity
        product.save(update_fields=['sold_quantity'])

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'id': product.id,
            'total_quantity': product.quantity,
            'sold_quantity': product.sold_quantity,
            'stock_left': product.stock_left,
            'in_stock': product.stock_left > 0,
        })

    return redirect('product_list')
