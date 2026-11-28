from typing import Any
from django.urls import reverse
from django.utils.decorators import method_decorator
from django.shortcuts import get_object_or_404, redirect
from django.http import HttpRequest, HttpResponse
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.views.decorators.http import require_POST
from django.db.models import QuerySet, F
from django.contrib.admin.views.decorators import staff_member_required
from offers.models import Offer
from .forms import OfferFilterForm, OfferForm
from config.utils import DataMixin


class OfferListView(DataMixin, ListView):
    model = Offer
    template_name = "offers/offer_list.html"
    context_object_name = "offers"

    title_page = "Предложения"

    extra_context = {
        "page_description": "Просмотр и сравнение предложений поставщиков"
    }

    def get_queryset(self) -> QuerySet:
        self.filter_form = OfferFilterForm(
            self.request.GET or None
        )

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

        self.sort = "default"

        if self.filter_form.is_valid():
            data = self.filter_form.cleaned_data

            self.sort = data["sort"] or "default"

            if data["country"]:
                offers = offers.filter(
                    product__country__icontains=data["country"]
                )

            if data["exclude_supplier"]:
                offers = offers.exclude(
                    supplier=data["exclude_supplier"]
                )

            if data["max_price"] is not None:
                offers = offers.up_to_price(
                    data["max_price"]
                )

            if data["max_delivery"] is not None:
                offers = offers.up_to_delivery_time_days(
                    data["max_delivery"]
                )

        return offers.order_by(
            order_by[self.sort],
            "id"
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["form"] = self.filter_form
        context["sort"] = self.sort
        context["total_offers"] = context["paginator"].count

        return context


class OfferDetailView(DataMixin, DetailView):
    model = Offer
    template_name = "offers/offer_detail.html"
    context_object_name = "offer"
    pk_url_kwarg = "offer_id"

    def get_queryset(self):
        return (
            Offer.objects
            .active()
            .select_related(
                'product',
                'supplier',
                'product__buyer_user',
                'product__buyer_supplier'
            )
            .annotate(
                min_order_price=F("price")*F("min_lots")
            )
        )

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)

        context["buyer_name"] = self.object.product.buyer.name
        context["buyer_type"] = self.object.product.buyer_type

        return self.get_mixin_context(
            context,
            title=f"Предложение №{self.object.pk}",
        )


@method_decorator(staff_member_required, name="dispatch")
class OfferCreateView(DataMixin, CreateView):
    title_page = "Создание предложения"

    model = Offer
    form_class = OfferForm
    template_name = "offers/offer_form.html"
    context_object_name = "offer"
    pk_url_kwarg = "offer_id"

    def form_valid(self, form):
        form.instance.status = Offer.Status.ACTIVE

        return super().form_valid(form)

    def get_success_url(self) -> str:
        return reverse(
            "offers:detail",
            kwargs={"offer_id": self.object.pk}
        )


@method_decorator(staff_member_required, name="dispatch")
class OfferUpdateView(DataMixin, UpdateView):
    title_page = "Редактирование предложения"

    model = Offer
    form_class = OfferForm
    template_name = "offers/offer_form.html"
    context_object_name = "offer"
    pk_url_kwarg = "offer_id"

    def get_queryset(self):
        return Offer.objects.active()

    def get_success_url(self) -> str:
        return reverse(
            "offers:detail",
            kwargs={"offer_id": self.object.pk}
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
