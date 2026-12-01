from django.db import models
from django.utils.text import slugify
from unidecode import unidecode
from django.urls import reverse
from django.core.exceptions import ValidationError
from offers.models import Offer
from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import transaction
from django.utils import timezone


class OrderStatus(models.TextChoices):
    DRAFT = "draft", "Черновик"
    OPEN = "open", "Опубликован"
    COMPLETED = "completed", "Завершён"
    CANCELLED = "cancelled", "Отменён"


class Order(models.Model):

    product = models.ForeignKey(
        'products.Product',
        on_delete=models.PROTECT,
        null=False,
        related_name='orders',
        verbose_name="Необходимый товар"
    )

    quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        validators=[MinValueValidator(Decimal("0.001"))],
        verbose_name="Количество",
        help_text="Укажите количество товара.",
    )

    buyer_user = models.ForeignKey(
        'users.User',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='orders',
        verbose_name="Покупатель — физическое лицо",
    )

    buyer_supplier = models.ForeignKey(
        'suppliers.Supplier',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='orders',
        verbose_name="Покупатель — организация",
    )

    selected_offer = models.ForeignKey(
        'offers.Offer',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='+',
        verbose_name="Выбранное предложение",
    )

    status = models.CharField(
        max_length=20,
        choices=OrderStatus.choices,
        default=OrderStatus.DRAFT
    )

    created_at = models.DateTimeField(auto_now_add=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)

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
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"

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
                name="order_exactly_one_buyer",
            ),
            models.CheckConstraint(
                condition=(
                    ~models.Q(status=OrderStatus.COMPLETED)
                    |
                    models.Q(selected_offer__isnull=False)
                ),
                name="order_status_complete_with_offer"
            )
        ]

    def clean(self):
        super().clean()

        if (
            self.status == OrderStatus.COMPLETED
            and self.selected_offer_id is None
        ):
            raise ValidationError(
                "Нельзя завершить заказ без выбранного предложения."
            )

        if self.selected_offer_id is None:
            return

        if not Offer.objects.active().filter(
            pk=self.selected_offer_id,
            order_id=self.pk,
        ).exists():
            raise ValidationError(
                "Выбранное предложение должно быть активным "
                "и относиться к этой заказу."
            )

    def soft_delete(self):
        if self.deleted_at is not None:
            return

        if (
            self.status == OrderStatus.COMPLETED
        ):
            raise ValidationError(
                "Нельзя удалить завершённый заказ."
            )

        with transaction.atomic():
            self.deleted_at = timezone.now()
            self.status = OrderStatus.CANCELLED
            self.selected_offer = None

            self.save(update_fields=[
                "deleted_at",
                "status",
                "selected_offer",
                "updated_at",
            ])

            self.offers.active().update(
                status=Offer.Status.PAUSED
            )

    def publish(self):
        if self.status != OrderStatus.DRAFT:
            raise ValidationError(
                "Опубликовать можно только черновик заказа."
            )

        self.status = OrderStatus.OPEN
        self.published_at = timezone.now()

        self.save(update_fields=[
            "status",
            "published_at",
            "updated_at",
        ])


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

    owner = models.ForeignKey(
        'users.User',
        on_delete=models.PROTECT,
        related_name='products',
        verbose_name="Владелец товара",
    )

    class Meta:
        verbose_name = "Продукт"
        verbose_name_plural = "Продукты"

    def __str__(self) -> str:
        return str(self.name)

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

    @property
    def can_edit(self):
        return not self.orders.filter(
            published_at__isnull=False
        ).exists()
