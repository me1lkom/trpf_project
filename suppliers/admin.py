from django.contrib import admin
from .models import Supplier, SupplierMember


class MemberInline(admin.TabularInline):
    model = SupplierMember
    # Не сработало, выдели и объясни почему. пока что скипнул, делал дальше
    fields = ("user", "user_email", )
    readonly_fields = ("user_email", )
    extra = 0

    @admin.display(description="Email пользователя")
    def user_email(self, obj):
        if obj and obj.user_id:
            return obj.user.email
        return "—"


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "inn", "phone", "email")
    list_display_links = ("name",)
    search_fields = ("name", "inn", "email")
    ordering = ("id",)
    list_per_page = 20

    inlines = (MemberInline, )


@admin.register(SupplierMember)
class SupplierMemberAdmin(admin.ModelAdmin):
    list_display = ("id", "supplier", "user", )
    list_display_links = ("id",)
    search_fields = (
        "supplier__name",
        "supplier__inn",
        "user__name",
        "user__email",
    )
    list_filter = ("supplier",)
    ordering = ("id",)
    list_per_page = 20
