from django.contrib import admin
from .models import Offer


@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "product",
        "product_country",
        "supplier",
        "price",
        "min_lots",
        "delivery_time_days",
        "status",
    )
    list_display_links = ("id", "product", "supplier",)
    list_filter = ("product", "supplier", "status", )
    list_select_related = ("product", "supplier", )
    autocomplete_fields = ("product", "supplier", )
    search_fields = ("product__name", "supplier__name", )
    ordering = ("id", )
    list_per_page = 20

    @admin.display(description="Страна", )
    def product_country(self, obj):
        return obj.product.country
    
