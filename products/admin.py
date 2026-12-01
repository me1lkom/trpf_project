from django.contrib import admin
from django.db.models import Count
from .models import Product, Order
from offers.models import Offer
from django.core.exceptions import ValidationError


class OfferInline(admin.TabularInline):
    model = Offer

    fields = (
        "supplier",
        "price",
        "min_lots",
        "delivery_time_days",
        "status",
    )

    readonly_fields = fields
    extra = 0
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "description",
        "country",
        "owner",
        "orders_count",
        "can_edit",
    )

    search_fields = (
        "name",
        "description",
        "owner__name",
    )

    list_filter = ("country",)
    list_display_links = ("name",)
    readonly_fields = ("id",)
    autocomplete_fields = ("owner",)
    ordering = ("id",)
    list_per_page = 20
    view_on_site = True

    actions = ("set_country_russia",)

    def get_queryset(self, request):
        qs = super().get_queryset(request)

        return qs.select_related("owner").annotate(
            orders_total=Count("orders")
        )

    def has_change_permission(self, request, obj=None):
        if obj is not None and not obj.can_edit:
            return False

        return super().has_change_permission(request, obj)

    @admin.display(description="Заказов", ordering="orders_total")
    def orders_count(self, obj):
        return obj.orders_total

    @admin.action(description="Установить страну: Россия")
    def set_country_russia(self, request, queryset):
        updated = queryset.exclude(
            orders__published_at__isnull=False
        ).update(country="Россия")

        self.message_user(
            request,
            f"Обновлено товаров: {updated}"
        )


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "product",
        "quantity",
        "buyer",
        "buyer_type",
        "status",
        "selected_offer",
        "offers_count",
        "created_at",
        "deleted_at",
    )

    search_fields = (
        "product__name",
        "buyer_user__name",
        "buyer_supplier__name",
    )

    list_filter = ("status", "created_at")
    list_display_links = ("id", "product")

    readonly_fields = (
        "id",
        "status",
        "created_at",
        "updated_at",
        "published_at",
        "deleted_at",
    )

    autocomplete_fields = (
        "product",
        "buyer_user",
        "buyer_supplier",
    )

    ordering = ("id",)
    list_per_page = 20

    inlines = (OfferInline,)

    actions = ("publish_orders", "soft_delete_orders")

    def get_queryset(self, request):
        qs = super().get_queryset(request)

        return qs.select_related(
            "product",
            "buyer_user",
            "buyer_supplier",
            "selected_offer",
        ).annotate(
            offers_total=Count("offers")
        )

    @admin.display(description="Предложений", ordering="offers_total")
    def offers_count(self, obj):
        return obj.offers_total

    @admin.display(description="Покупатель")
    def buyer(self, obj):
        return obj.buyer

    @admin.display(description="Тип покупателя")
    def buyer_type(self, obj):
        return obj.buyer_type

    @admin.action(description="Опубликовать заказы")
    def publish_orders(self, request, queryset):
        for order in queryset:
            try:
                order.publish()
            except ValidationError as e:
                self.message_user(
                    request,
                    f"Заказ №{order.pk}: {', '.join(e.messages)}",
                    level="error",
                )

    @admin.action(description="Удалить заказы")
    def soft_delete_orders(self, request, queryset):
        for order in queryset:
            try:
                order.soft_delete()
            except ValidationError as e:
                self.message_user(
                    request,
                    f"Заказ №{order.pk}: {', '.join(e.messages)}",
                    level="error",
                )

    def has_delete_permission(self, request, obj=None):
        return False
