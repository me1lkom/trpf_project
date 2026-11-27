from django.db import models
from django.db import transaction


class OfferQuerySet(models.QuerySet):
    def up_to_price(self, max_price):
        return self.filter(price__lte=max_price)

    def up_to_delivery_time_days(self, max_delivery):
        return self.filter(delivery_time_days__lte=max_delivery)

    def from_supplier(self, supplier_id):
        return self.filter(supplier_id=supplier_id)

    def active(self):
        return self.filter(status=self.model.Status.ACTIVE)

    def paused(self):
        return self.filter(status=self.model.Status.PAUSED)

    def archived(self):
        return self.filter(status=self.model.Status.ARCHIVED)


class OfferManager(
    models.Manager.from_queryset(OfferQuerySet)
):
    pass


class Offer(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Активно"
        PAUSED = "paused", "Приостановлено"
        ARCHIVED = "archived", "В архиве"

    product = models.ForeignKey(
        'products.Product',
        on_delete=models.CASCADE,
        related_name='offers'
    )

    supplier = models.ForeignKey(
        'suppliers.Supplier',
        on_delete=models.CASCADE,
        related_name='offers'
    )

    price = models.FloatField()
    min_lots = models.FloatField()
    delivery_time_days = models.PositiveIntegerField()

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.ACTIVE,
        verbose_name="Статус предложения",
    )

    # как пример использования GeneratedField.
    # не раскоменчивать и не мигрировать.
    # min_order_price = models.GeneratedField(
    #     expression=models.F("price") * models.F("min_lots"),
    #     output_field=models.FloatField(),
    #     db_persist=True,
    #     verbose_name="Стоимость минимальной партии"
    # )

    objects = OfferManager()

    class Meta:
        verbose_name = "Предложение"
        verbose_name_plural = "Предложения"

    def __str__(self) -> str:
        return f'Предложение {self.id}'

    @transaction.atomic
    def save(self, *args, **kwargs):
        from products.models import Product

        super().save(*args, **kwargs)

        products = Product.objects.filter(
            selected_offer_id=self.pk,
        )

        if self.status == self.Status.ACTIVE:
            products = products.exclude(pk=self.product_id)

        products.update(selected_offer=None)
