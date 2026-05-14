from urllib.parse import quote

from .models import Product


# Product cards use these photos when the Product.image_url field is empty.
# To change an image later, edit only the product name row below.
IMAGE_SERVICE_BASE = ''
PRODUCT_IMAGE_WIDTH = 900
PRODUCT_IMAGE_HEIGHT = 675


def product_photo_url(search_words, lock):
    """Build one stable grocery photo URL from readable search words."""
    image_tags = quote(search_words.lower().replace(' ', ','), safe=',')
    return f'{IMAGE_SERVICE_BASE}/{PRODUCT_IMAGE_WIDTH}/{PRODUCT_IMAGE_HEIGHT}/{image_tags}?lock={lock}'


# Exact product-name image map.
# Key = Product.name in lowercase, value = matching product card image.
PRODUCT_IMAGE_BY_NAME = {
    # Rice, pulses, and pantry staples
    'basmati rice': product_photo_url('basmati rice grain', 101),
    'sona masoori rice': product_photo_url('rice bowl grains', 102),
    'wheat flour': product_photo_url('wheat flour atta', 103),
    'sugar': product_photo_url('white sugar', 104),
    'salt': product_photo_url('salt crystals', 105),
    'cooking oil': product_photo_url('cooking oil bottle', 106),
    'mustard oil': product_photo_url('mustard oil bottle', 107),
    'turmeric powder': product_photo_url('turmeric powder', 108),
    'red chilli powder': product_photo_url('red chilli powder', 109),
    'garam masala': product_photo_url('indian spices masala', 110),
    'toor dal': product_photo_url('yellow lentils dal', 111),
    'moong dal': product_photo_url('moong dal lentils', 112),
    'chana dal': product_photo_url('chana dal lentils', 113),
    'chickpeas': product_photo_url('chickpeas', 114),
    'rajma': product_photo_url('kidney beans', 115),
    'jam': product_photo_url('jam jar', 116),
    'honey': product_photo_url('honey jar', 117),

    # Beverages
    'tea powder': product_photo_url('tea powder', 201),
    'coffee': product_photo_url('coffee beans', 202),
    'water bottle': product_photo_url('water bottle', 203),
    'fruit juice': product_photo_url('fruit juice carton', 204),
    'soft drink': product_photo_url('soft drink bottle', 205),

    # Dairy, eggs, and bakery
    'milk': product_photo_url('milk bottle', 301),
    'curd': product_photo_url('yogurt curd', 302),
    'paneer': product_photo_url('paneer cheese', 303),
    'butter': product_photo_url('butter block', 304),
    'cheese slices': product_photo_url('cheese slices', 305),
    'eggs': product_photo_url('eggs', 306),
    'bread': product_photo_url('bread loaf', 307),
    'burger buns': product_photo_url('burger buns', 308),
    'rusk': product_photo_url('rusk toast', 309),

    # Fruits
    'apple': product_photo_url('apple fruit', 401),
    'banana': product_photo_url('banana fruit', 402),
    'orange': product_photo_url('orange fruit', 403),
    'grapes': product_photo_url('grapes fruit', 404),
    'mango': product_photo_url('mango fruit', 405),
    'watermelon': product_photo_url('watermelon fruit', 406),
    'papaya': product_photo_url('papaya fruit', 407),

    # Vegetables
    'tomato': product_photo_url('tomato vegetable', 501),
    'potato': product_photo_url('potato vegetable', 502),
    'onion': product_photo_url('onion vegetable', 503),
    'carrot': product_photo_url('carrot vegetable', 504),
    'cucumber': product_photo_url('cucumber vegetable', 505),
    'spinach': product_photo_url('spinach leaves', 506),
    'cauliflower': product_photo_url('cauliflower vegetable', 507),
    'green peas': product_photo_url('green peas', 508),
    'capsicum': product_photo_url('bell pepper capsicum', 509),

    # Snacks
    'biscuits': product_photo_url('biscuits cookies', 601),
    'namkeen': product_photo_url('namkeen snack', 602),
    'noodles': product_photo_url('noodles packet', 603),
    'pasta': product_photo_url('pasta', 604),

    # Household and personal care
    'soap': product_photo_url('soap bar', 701),
    'shampoo': product_photo_url('shampoo bottle', 702),
    'toothpaste': product_photo_url('toothpaste tube', 703),
    'detergent powder': product_photo_url('detergent powder', 704),
    'dishwash liquid': product_photo_url('dishwash liquid', 705),
    'floor cleaner': product_photo_url('floor cleaner bottle', 706),
    'hand wash': product_photo_url('hand wash bottle', 707),
}


# Keyword fallback for products added later from admin with similar names.
PRODUCT_IMAGE_BY_KEYWORD = [
    ('mustard', product_photo_url('mustard oil bottle', 801)),
    ('oil', product_photo_url('cooking oil bottle', 802)),
    ('bread', product_photo_url('bread loaf', 803)),
    ('bun', product_photo_url('burger buns', 804)),
    ('rice', product_photo_url('rice grains', 805)),
    ('dal', product_photo_url('lentils dal', 806)),
    ('egg', product_photo_url('eggs', 807)),
    ('milk', product_photo_url('milk bottle', 808)),
    ('tea', product_photo_url('tea powder', 809)),
    ('coffee', product_photo_url('coffee beans', 810)),
    ('water', product_photo_url('water bottle', 811)),
    ('soap', product_photo_url('soap bar', 812)),
]


CATEGORY_IMAGE_FALLBACKS = {
    Product.CATEGORY_FRUITS: product_photo_url('fresh fruits basket', 901),
    Product.CATEGORY_VEGETABLES: product_photo_url('fresh vegetables market', 902),
    Product.CATEGORY_DAIRY: product_photo_url('milk dairy eggs', 903),
    Product.CATEGORY_BAKERY: product_photo_url('bakery bread', 904),
    Product.CATEGORY_PANTRY: product_photo_url('grocery pantry staples', 905),
    Product.CATEGORY_PULSES: product_photo_url('rice lentils pulses', 906),
    Product.CATEGORY_SNACKS: product_photo_url('snacks packets', 907),
    Product.CATEGORY_BEVERAGES: product_photo_url('drinks bottles beverages', 908),
    Product.CATEGORY_HOUSEHOLD: product_photo_url('cleaning supplies', 909),
    Product.CATEGORY_PERSONAL: product_photo_url('personal care products', 910),
}

DEFAULT_PRODUCT_IMAGE = product_photo_url('grocery store products', 999)


def get_product_image(product):
    """Return the image shown in the product card for one product."""
    if product.image_url:
        return product.image_url

    product_name = product.name.strip().lower()
    exact_image = PRODUCT_IMAGE_BY_NAME.get(product_name)
    if exact_image:
        return exact_image

    for keyword, image_url in PRODUCT_IMAGE_BY_KEYWORD:
        if keyword in product_name:
            return image_url

    return CATEGORY_IMAGE_FALLBACKS.get(product.category, DEFAULT_PRODUCT_IMAGE)
