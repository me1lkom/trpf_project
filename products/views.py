from typing import Any
from django.contrib.admin.views.decorators import staff_member_required
from django.utils.decorators import method_decorator
from django.views.generic import ListView, DetailView, UpdateView
from django.db.models import QuerySet, Min, Max, Avg
from django.db.models.functions import Round
from products.models import Product
from offers.models import Offer
from .forms import ProductForm
from config.utils import DataMixin


class ProductListView(DataMixin, ListView):
    model = Product
    template_name = "products/product_list.html"
    context_object_name = "products"
    ordering = "id"

    title_page = "Товары"

    extra_context = {
        "page_description": "Просмотр товаров"
    }

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["total_products"] = context["paginator"].count

        return context


class ProductDetailView(DataMixin, DetailView):
    model = Product
    template_name = "products/product_detail.html"
    context_object_name = "product"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_queryset(self) -> QuerySet:
        return Product.objects.select_related(
            "buyer_user",
            "buyer_supplier",
        )

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)

        product = self.object

        order_by = {
            'default': 'id',
            'price': 'price',
            'delivery': 'delivery_time_days'
        }

        sort = self.request.GET.get('sort', 'default')
        sorting = order_by.get(sort, order_by['default'])

        offers = (
            Offer.objects
            .active()
            .filter(product_id=product.pk)
        )

        context["offers"] = (
            offers
            .select_related("supplier")
            .order_by(sorting)
        )

        context["price_stat"] = offers.aggregate(
            min_price=Min("price"),
            max_price=Max("price"),
            avg_price=Round(Avg("price"), 2),
        )

        context["buyers_name"] = product.buyer.name
        context["buyers_type"] = product.buyer_type

        return self.get_mixin_context(
            context,
            title=self.object.name,
        )


@method_decorator(staff_member_required, name="dispatch")
class ProductUpdateView(DataMixin, UpdateView):
    title_page = "Редактирование товара"

    model = Product
    form_class = ProductForm
    template_name = "products/product_form.html"
    context_object_name = "product"
    slug_field = "slug"
    slug_url_kwarg = "slug"
