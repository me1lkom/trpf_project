from django.shortcuts import render
from django.http import HttpRequest, HttpResponse
from django.db.models import QuerySet, Count, Q
from suppliers.models import Supplier
from products.models import Product
from offers.models import Offer
from users.models import User
from django.views.generic import TemplateView


class HomePageView(TemplateView):
    template_name = "homepage/index.html"

    # statistics


def statistics(request: HttpRequest) -> HttpResponse:

    offers_to_suppliers: QuerySet[Supplier] = (
        Supplier.objects
        .annotate(
            count_offers=Count('offers'),
            count_active_offers=Count(
                'offers',
                filter=Q(offers__status=Offer.Status.ACTIVE)
            ),
            count_paused_offers=Count(
                'offers',
                filter=Q(offers__status=Offer.Status.PAUSED)
            ),
            count_archived_offers=Count(
                'offers',
                filter=Q(offers__status=Offer.Status.ARCHIVED)
            )
        )
        .order_by('id')
    )

    offers_to_products: QuerySet[Product] = (
        Product.objects
        .annotate(
            count_offers=Count('offers'),
            count_active_offers=Count(
                'offers',
                filter=Q(offers__status=Offer.Status.ACTIVE)
            ),
            count_paused_offers=Count(
                'offers',
                filter=Q(offers__status=Offer.Status.PAUSED)
            ),
            count_archived_offers=Count(
                'offers',
                filter=Q(offers__status=Offer.Status.ARCHIVED)
            )
        )
        .order_by('id')
    )

    offer_counts = Offer.objects.aggregate(
        count_offers=Count("id"),
        count_active_offers=Count(
            "id",
            filter=Q(status=Offer.Status.ACTIVE)
        ),
        count_paused_offers=Count(
            "id",
            filter=Q(status=Offer.Status.PAUSED)
        ),
        count_archived_offers=Count(
            "id",
            filter=Q(status=Offer.Status.ARCHIVED)
        ),
    )

    count_suppliers: int = Supplier.objects.count()

    count_users: int = User.objects.count()

    context: dict[str, int | QuerySet[Product] | QuerySet[Supplier]] = {
        'offers_to_suppliers': offers_to_suppliers,
        'offers_to_products': offers_to_products,
        **offer_counts,
        'count_suppliers': count_suppliers,
        'count_users': count_users,
    }

    return render(request, 'homepage/statistics.html', context)


def page_not_found(request: HttpRequest, exception: Exception) -> HttpResponse:
    return render(
        request,
        '404.html',
        status=404,
    )
