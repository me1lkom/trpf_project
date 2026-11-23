from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpRequest, HttpResponse
from django.views.decorators.http import require_POST
from django.db.models import QuerySet, F
from django.contrib.admin.views.decorators import staff_member_required
from offers.models import Offer
from django.core.paginator import Paginator
from .forms import OfferFilterForm, OfferForm


def offer_list(request: HttpRequest) -> HttpResponse:
    form = OfferFilterForm(request.GET or None)

    order_by = {
        "default": "id",
        "price": "price",
        "delivery": "delivery_time_days",
        "supplier_name": "supplier__name",
    }

    offers: QuerySet[Offer] = (
        Offer.objects
        .active()
        .select_related("product", "supplier")
        .annotate(
            min_order_price=F("price") * F("min_lots")
        )
    )

    sort = "default"

    if form.is_valid():
        data = form.cleaned_data

        sort = data["sort"] or "default"

        if data["country"]:
            offers = offers.filter(
                product__country__icontains=data["country"]
            )

        if data["exclude_supplier"]:
            offers = offers.exclude(
                supplier=data["exclude_supplier"]
            )

        if data["max_price"] is not None:
            if data["max_price"] > 0:
                offers = offers.up_to_price(
                    data["max_price"]
                )

        if data["max_delivery"] is not None:
            if data["max_delivery"] > 0:
                offers = offers.up_to_delivery_time_days(
                    data["max_delivery"]
                )

    offers = offers.order_by(
        order_by[sort],
        "id",
    )

    paginator = Paginator(offers, 5)
    page_obj = paginator.get_page(
        request.GET.get("page")
    )

    context = {
        "form": form,
        "offers": page_obj,
        "page_obj": page_obj,
        "sort": sort,
    }

    return render(
        request,
        "offers/offer_list.html",
        context,
    )


def offer_details(request: HttpRequest, offer_id: int) -> HttpResponse:
    offer: Offer = get_object_or_404(
        Offer.objects
        .active()
        .select_related(
            'product',
            'supplier',
            'product__buyer_record__user',
            'product__buyer_record__supplier'
        )
        .annotate(
            min_order_price=F("price")*F("min_lots")
        ),
        pk=offer_id
    )

    buyer = getattr(offer.product, 'buyer_record', None)

    if buyer is None:
        buyers_name = None
        buyers_type = None
    elif buyer.user_id is not None:
        buyers_name = buyer.user.name
        buyers_type = 'Физ лицо'
    else:
        buyers_name = buyer.supplier.name
        buyers_type = 'Организация'

    context = {
        'offer': offer,
        'buyers_name': buyers_name,
        'buyers_type': buyers_type
    }

    return render(
        request,
        "offers/offer_detail.html",
        context
    )


@staff_member_required
def offer_create(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = OfferForm(request.POST)

        if form.is_valid():
            offer = form.save()

            return redirect(
                "offers:detail",
                offer_id=offer.pk,
            )
    else:
        form = OfferForm()

    return render(
        request,
        "offers/offer_form.html",
        {"form": form},
    )


@staff_member_required
def offer_update(request: HttpRequest, offer_id: int) -> HttpResponse:
    offer = get_object_or_404(
        Offer.objects.active(),
        pk=offer_id,
    )

    if request.method == "POST":
        form = OfferForm(request.POST, instance=offer)

        if form.is_valid():
            form.save()

            return redirect(
                "offers:detail",
                offer_id=offer.pk,
            )
    else:
        form = OfferForm(instance=offer)

    return render(
        request,
        "offers/offer_form.html",
        {
            "form": form,
            "offer": offer,
        },
    )


@staff_member_required
@require_POST
def offer_archive(request: HttpRequest, offer_id: int) -> HttpResponse:
    offer = get_object_or_404(
        Offer.objects.active(),
        pk=offer_id,
    )

    offer.status = Offer.Status.ARCHIVED
    offer.save(update_fields=["status"])

    return redirect("offers:list")
