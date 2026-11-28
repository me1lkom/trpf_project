from typing import Any
from django.views.generic import ListView, DetailView
from django.db.models import QuerySet, Prefetch
from suppliers.models import Supplier
from offers.models import Offer
from config.utils import DataMixin


class SupplierListView(DataMixin, ListView):
    model = Supplier
    template_name = "suppliers/supplier_list.html"
    context_object_name = "suppliers"

    title_page = "Поставщики"

    extra_context = {
        "page_description": "Просмотр поставщиков с поиском по названию"
    }

    def get_queryset(self) -> QuerySet:
        self.searching_supplier = self.request.GET.get(
            'search', default=''
        ).strip()

        suppliers = Supplier.objects.all()

        if self.searching_supplier:
            suppliers = suppliers.filter(
                name__icontains=self.searching_supplier
            )

        return suppliers.order_by("id")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["searching_supplier"] = self.searching_supplier
        context["total_suppliers"] = context["paginator"].count

        return context


class SupplierDetailView(DataMixin, DetailView):
    model = Supplier
    template_name = "suppliers/supplier_detail.html"
    context_object_name = "supplier"
    pk_url_kwarg = "supplier_id"

    def get_queryset(self) -> QuerySet:
        return Supplier.objects.prefetch_related(
            Prefetch(
                "offers",
                queryset=(
                    Offer.objects
                    .active()
                    .select_related("product")
                ),
                to_attr="active_offers",
            ),
            "members__user",
        )

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)

        context["offers"] = self.object.active_offers
        context["members"] = self.object.members.all()

        return self.get_mixin_context(
            context,
            title=self.object.name,
        )
