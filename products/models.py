from django.db import models
from django.utils.text import slugify
from unidecode import unidecode
from django.urls import reverse
from django.core.exceptions import ValidationError
from offers.models import Offer


class Product(models.Model):
    name = models.CharField(
        max_length=200,
        verbose_name="Название"
    )
    description = models.TextField(
        verbose_name="Описание"
    )
    country = models.CharField(
        max_length=100,
        verbose_name="Страна",
        help_text="Укажите страну производителя."
    )

    slug = models.SlugField(
        max_length=180,
        unique=True,
        editable=False,
        verbose_name="URL-идентификатор",
    )

    image = models.ImageField(
        upload_to="products/",
        blank=True,
        null=True,
        verbose_name="Изображение",
    )

    buyer_user = models.ForeignKey(
        'users.User',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='requested_products',
        verbose_name="Покупатель — физическое лицо",
    )

    buyer_supplier = models.ForeignKey(
        'suppliers.Supplier',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='requested_products',
        verbose_name="Покупатель — организация",
    )

    selected_offer = models.ForeignKey(
        'offers.Offer',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='+',
        verbose_name="Выбранное предложение",
    )

    @property
    def buyer(self):
        return self.buyer_user or self.buyer_supplier

    @property
    def buyer_type(self):
        if self.buyer_user_id is not None:
            return "Физ лицо"

        if self.buyer_supplier_id is not None:
            return "Организация"

        return None

    class Meta:
        verbose_name = "Продукт"
        verbose_name_plural = "Продукты"

        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(
                        buyer_user__isnull=False,
                        buyer_supplier__isnull=True,
                    )
                    |
                    models.Q(
                        buyer_user__isnull=True,
                        buyer_supplier__isnull=False,
                    )
                ),
                name="product_exactly_one_buyer",
            ),
        ]

    def __str__(self) -> str:
        return str(self.name)

    def clean(self):
        super().clean()

        if self.selected_offer_id is None:
            return

        if not Offer.objects.active().filter(
            pk=self.selected_offer_id,
            product_id=self.pk,
        ).exists():
            raise ValidationError(
                "Выбранное предложение должно быть активным "
                "и относиться к данному товару."
            )

    def save(self, *args, **kwargs):
        if not self.slug:
            transliterated_name = unidecode(self.name)
            base_slug = slugify(transliterated_name) or "product"

            if self.pk:
                self.slug = f"{base_slug}-{self.pk}"
            else:
                super().save(*args, **kwargs)

                self.slug = f"{base_slug}-{self.pk}"
                super().save(update_fields=["slug"])
                return

        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse(
            "products:detail",
            kwargs={"slug": self.slug},
        )
