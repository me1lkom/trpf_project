from django.contrib import admin
from django.db.models import Count
from .models import Product, ProductBuyers
from offers.models import Offer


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


class ProductBuyersInline(admin.TabularInline):
    model = ProductBuyers
    fields = (
        "user",
        "supplier",
    )
    extra = 0
    can_delete = False


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "description", "country", "offers_count", )
    search_fields = ("name", "description", )
    list_filter = ("country",)
    list_display_links = ("name", )
    list_editable = ("country", )
    readonly_fields = ("id", )
    ordering = ("id",)
    list_per_page = 20
    view_on_site = True

    inlines = (OfferInline, ProductBuyersInline, )

    actions = ("set_country_russia",)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(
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


@admin.register(ProductBuyers)
class ProductBuyersAdmin(admin.ModelAdmin):
    list_display = ("id", "product", "user", "supplier", )
    search_fields = (
        "product__name",
        "user__name",
        "supplier__name",
    )
    ordering = ("id", )
    list_per_page = 20
