from django.test import TestCase
from django.urls import reverse

from suppliers.models import Supplier
from products.models import Product
from offers.models import Offer


class SupplierTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.supplier = Supplier.objects.create(
            name="Тестовый поставщик",
            inn="7701234567",
            phone="+79990000000",
            email="test@example.com"
        )

        product = Product.objects.create(
            name="Тестовый товар",
            description="Описание",
            country="Россия",
            buyer_supplier=cls.supplier,
        )

        cls.active_offer = Offer.objects.create(
            supplier=cls.supplier,
            product=product,
            price=100,
            min_lots=10,
            delivery_time_days=5,
            status=Offer.Status.ACTIVE
        )

        Offer.objects.create(
            supplier=cls.supplier,
            product=product,
            price=200,
            min_lots=10,
            delivery_time_days=5,
            status=Offer.Status.PAUSED
        )

        Offer.objects.create(
            supplier=cls.supplier,
            product=product,
            price=300,
            min_lots=10,
            delivery_time_days=5,
            status=Offer.Status.ARCHIVED
        )

    def test_supplier_detail_shows_only_active_offers(self):
        url = reverse(
            "suppliers:detail",
            args=[self.supplier.pk]
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)

        offers = response.context["offers"]

        self.assertEqual(len(offers), 1)
        self.assertEqual(
            offers[0].pk,
            self.active_offer.pk
        )
