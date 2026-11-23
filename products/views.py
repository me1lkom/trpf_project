from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.admin.views.decorators import staff_member_required
from django.http import HttpRequest, HttpResponse
from django.db.models import QuerySet, Min, Max, Avg
from django.db.models.functions import Round
from products.models import Product
from offers.models import Offer
from .forms import ProductForm


def product_list(request: HttpRequest) -> HttpResponse:
    products: QuerySet[Product] = Product.objects.all().order_by('id')

    context: dict[str, QuerySet[Product]] = {
        'products': products,
    }

    return render(request, 'products/product_list.html', context)


def product_details(request: HttpRequest, slug: str) -> HttpResponse:
    product: Product = get_object_or_404(
        Product.objects.select_related(
            'buyer_record__user',
            'buyer_record__supplier'
        ),
        slug=slug
    )

    product_id = product.pk

    buyer = getattr(product, 'buyer_record', None)

    if buyer is None:
        buyers_name = None
        buyers_type = None
    elif buyer.user_id is not None:
        buyers_name = buyer.user.name
        buyers_type = 'Физ лицо'
    else:
        buyers_name = buyer.supplier.name
        buyers_type = 'Организация'

    order_by = {
        'default': 'id',
        'price': 'price',
        'delivery': 'delivery_time_days'
    }

    sort = request.GET.get('sort', 'default')
    sorting = order_by.get(sort, order_by['default'])

    offers: QuerySet[Offer] = (
        Offer.objects
        .active()
        .filter(product_id=product_id)
        .select_related('supplier')
        .order_by(sorting)
    )

    price_stat = (
        Offer.objects
        .active()
        .filter(product_id=product_id)
        .aggregate(
            min_price=Min('price'),
            max_price=Max('price'),
            avg_price=Round(Avg('price'), 2),
        )
    )

    context = {
        'product': product,
        'offers': offers,
        'buyers_name': buyers_name,
        'buyers_type': buyers_type,
        'price_stat': price_stat
    }

    return render(
        request,
        'products/product_detail.html',
        context
    )


@staff_member_required
def product_update(request: HttpRequest, slug: str) -> HttpResponse:
    product = get_object_or_404(
        Product,
        slug=slug,
    )

    if request.method == "POST":
        form = ProductForm(
            request.POST,
            request.FILES,
            instance=product,
        )

        if form.is_valid():
            form.save()

            return redirect(product.get_absolute_url())
    else:
        form = ProductForm(instance=product)

    return render(
        request,
        "products/product_form.html",
        {
            "form": form,
            "product": product,
        },
    )
