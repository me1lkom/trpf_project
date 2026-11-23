from django import forms

from suppliers.models import Supplier
from .models import Offer


class OfferFilterForm(forms.Form):
    max_price = forms.FloatField(
        required=False,
        min_value=0,
        label="Максимальная цена, ₽",
        widget=forms.NumberInput(attrs={
            "class": "form-control",
            "placeholder": "Например, 10000",
            "min": "0",
            "step": "0.01",
        }),
    )

    max_delivery = forms.IntegerField(
        required=False,
        min_value=0,
        label="Срок доставки до, дней",
        widget=forms.NumberInput(attrs={
            "class": "form-control",
            "placeholder": "Например, 7",
            "min": "0",
        }),
    )

    country = forms.CharField(
        required=False,
        max_length=100,
        label="Страна производства",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Например, Китай",
        }),
    )

    exclude_supplier = forms.ModelChoiceField(
        queryset=Supplier.objects.order_by("name"),
        required=False,
        label="Исключить поставщика",
        empty_label="Никого",
        widget=forms.Select(attrs={
            "class": "form-select",
        }),
    )

    sort = forms.ChoiceField(
        required=False,
        label="Сортировать по",
        initial="default",
        choices=[
            ("default", "ID"),
            ("price", "Цене"),
            ("delivery", "Сроку поставки"),
            ("supplier_name", "Названию поставщика"),
        ],
        widget=forms.Select(attrs={
            "class": "form-select",
        }),
    )


class OfferForm(forms.ModelForm):
    class Meta:
        model = Offer

        fields = (
            "product",
            "supplier",
            "price",
            "min_lots",
            "delivery_time_days",
        )

        labels = {
            "product": "Товар",
            "supplier": "Поставщик",
            "price": "Цена, ₽",
            "min_lots": "Минимальная партия",
            "delivery_time_days": "Срок доставки, дней",
        }

        widgets = {
            "product": forms.Select(
                attrs={"class": "form-select"}
            ),
            "supplier": forms.Select(
                attrs={"class": "form-select"}
            ),
            "price": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "step": "0.01",
                }
            ),
            "min_lots": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "step": "0.01",
                }
            ),
            "delivery_time_days": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": "0",
                }
            ),
        }

    def clean_price(self):
        price = self.cleaned_data["price"]

        if price <= 0:
            raise forms.ValidationError(
                "Цена должна быть больше нуля."
            )

        return price

    def clean_min_lots(self):
        min_lots = self.cleaned_data["min_lots"]

        if min_lots <= 0:
            raise forms.ValidationError(
                "Минимальная партия должна быть больше нуля."
            )

        return min_lots
