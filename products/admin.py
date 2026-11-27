from django.contrib import admin
from django.db.models import Count
from .models import Product
from offers.models import Offer
from .forms import ProductForm


class OfferInline(admin.TabularInline):
    model = Offer
    fields = (
        "supplier",
        "price",
        "min_lots",
        "delivery_time_days",
        "status",
    )
    extra = 0
    can_delete = False


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    form = ProductForm

    list_display = (
        "id",
        "name",
        "description",
        "country",
        "buyer",
        "buyer_type",
        "selected_offer",
        "offers_count",
    )
    search_fields = (
        "name",
        "description",
        "buyer_user__name",
        "buyer_supplier__name",
    )
    list_filter = ("country",)
    list_display_links = ("name", )
    list_editable = ("country", )
    readonly_fields = ("id", )
    ordering = ("id",)
    list_per_page = 20
    view_on_site = True

    inlines = (OfferInline, )

    actions = ("set_country_russia",)

    def get_queryset(self, request):
        qs = super().get_queryset(request)

        return qs.select_related(
            "buyer_user",
            "buyer_supplier",
            "selected_offer",
        ).annotate(
            offers_total=Count("offers")
        )

    @admin.display(description="Предложений", ordering="offers_total")
    def offers_count(self, obj):
        return obj.offers_total

    @admin.action(description="Установить страну: Россия")
    def set_country_russia(self, request, queryset):
        updated = queryset.update(country="Россия")

        self.message_user(
            request,
            f"Обновлено товаров: {updated}"
        )

    @admin.display(description="Покупатель")
    def buyer(self, obj):
        return obj.buyer

    @admin.display(description="Тип покупателя")
    def buyer_type(self, obj):
        return obj.buyer_type
