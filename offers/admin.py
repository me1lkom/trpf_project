from django.contrib import admin
from .models import Offer


@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "order",
        "product",
        "product_country",
        "supplier",
        "price",
        "min_lots",
        "delivery_time_days",
        "status",
        "order_deleted",
    )

    list_display_links = ("id", "order", "supplier")

    list_display_links = ("id", "order", "supplier")
    list_filter = ("order__product", "supplier", "status")
    list_select_related = ("order__product", "supplier")
    autocomplete_fields = ("order", "supplier")

    search_fields = (
        "order__product__name",
        "supplier__name",
    )

    ordering = ("id", )
    list_per_page = 20

    @admin.display(description="Товар")
    def product(self, obj):
        return obj.order.product

    @admin.display(description="Страна")
    def product_country(self, obj):
        return obj.order.product.country

    @admin.display(
        description="Заказ удалён",
        boolean=True,
    )
    def order_deleted(self, obj):
        return obj.order.deleted_at is not None
