from .models import Product


def product_context(request):
    products_count = Product.objects.count()

    return {
        "site_name": "Сравнение предложений поставщиков",
        "products_count": products_count,
    }
