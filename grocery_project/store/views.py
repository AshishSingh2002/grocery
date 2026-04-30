from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from .models import Product





FEATURED_PRODUCTS = [
    {
        'name': 'Water Bottle',
        'image': 'https://images.unsplash.com/photo-1523362628745-0c100150b504?auto=format&fit=crop&w=800&q=80',
        'description': 'Fresh drinking water for daily hydration.',
    },
    {
        'name': 'Eggs',
        'image': 'https://images.unsplash.com/photo-1582722872445-44dc5f7e3c8f?auto=format&fit=crop&w=800&q=80',
        'description': 'Protein-rich farm eggs for breakfast and baking.',
    },
    {
        'name': 'Tomato',
        'image': 'https://images.unsplash.com/photo-1592924357228-91a4daadcfea?auto=format&fit=crop&w=800&q=80',
        'description': 'Juicy tomatoes for curries, salads, and sauces.',
    },
    {
        'name': 'Potato',
        'image': 'https://images.unsplash.com/photo-1518977676601-b53f82aba655?auto=format&fit=crop&w=800&q=80',
        'description': 'Fresh potatoes for everyday home cooking.',
    },
]


def get_product_image(product_name):
    name = product_name.lower()

    if 'water' in name or 'bottle' in name:
        return FEATURED_PRODUCTS[0]['image']
    if 'egg' in name:
        return FEATURED_PRODUCTS[1]['image']
    if 'tomato' in name:
        return FEATURED_PRODUCTS[2]['image']
    if 'potato' in name:
        return FEATURED_PRODUCTS[3]['image']

    return 'https://images.unsplash.com/photo-1542838132-92c53300491e?auto=format&fit=crop&w=800&q=80'


def product_list(request):
    query = request.GET.get('q', '').strip()
    products = Product.objects.all()

    if query:
        products = products.filter(name__icontains=query)

    product_cards = [
        {
            'id': product.id,
            'name': product.name,
            'total_quantity': product.quantity,
            'sold_quantity': product.sold_quantity,
            'stock_left': product.stock_left,
            'image': get_product_image(product.name),
        }
        for product in products
    ]

    featured_products = FEATURED_PRODUCTS
    if query:
        featured_products = [
            product for product in FEATURED_PRODUCTS
            if query.lower() in product['name'].lower()
        ]

    return render(request, 'store/index.html', {
        'products': product_cards,
        'featured_products': featured_products,
        'query': query,
    })


def buy_product(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if request.method == 'POST' and product.stock_left > 0:
        quantity = request.POST.get('quantity', '1')

        try:
            quantity = int(quantity)
        except ValueError:
            quantity = 1

        quantity = max(quantity, 1)
        quantity = min(quantity, product.stock_left)
        product.sold_quantity += quantity
        product.save()

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'id': product.id,
            'total_quantity': product.quantity,
            'sold_quantity': product.sold_quantity,
            'stock_left': product.stock_left,
            'in_stock': product.stock_left > 0,
        })

    return redirect('product_list')
