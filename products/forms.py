from django import forms

from .models import Product
from offers.models import Offer


class ProductForm(forms.ModelForm):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if "selected_offer" in self.fields:
            self.fields["selected_offer"].queryset = (
                Offer.objects.active().filter(
                    product_id=self.instance.pk
                )
            )

    class Meta:
        model = Product

        fields = (
            "name",
            "description",
            "country",
            "image",
            "buyer_user",
            "buyer_supplier",
            "selected_offer",
        )

        widgets = {
            "name": forms.TextInput(
                attrs={"class": "form-control"}
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                }
            ),
            "country": forms.TextInput(
                attrs={"class": "form-control"}
            ),
            "image": forms.ClearableFileInput(
                attrs={"class": "form-control"}
            ),
            "buyer_user": forms.Select(
                attrs={"class": "form-select"}
            ),
            "buyer_supplier": forms.Select(
                attrs={"class": "form-select"}
            ),
            "selected_offer": forms.Select(
                attrs={"class": "form-select"}
            ),
        }

        help_texts = {
            "buyer_user":
                "Укажите покупателя, если он является физическим лицом.",
            "buyer_supplier":
                "Укажите покупателя, если он является организацией.",
            "selected_offer":
                "Выберите наиболее подходящее предложение.",
        }
