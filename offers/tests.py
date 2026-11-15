from django.test import TestCase

from offers.models import Offer
from products.models import Product
from suppliers.models import Supplier


class OfferStatusTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        product = Product.objects.create(
            name="Тестовый товар",
            description="Описание",
            country="Россия"
        )

        supplier = Supplier.objects.create(
            name="Тестовый поставщик",
            inn="7701234567",
            phone="+79990000000",
            email="test@example.com"
        )

        cls.active_offer = Offer.objects.create(
            product=product,
            supplier=supplier,
            price=200,
            min_lots=10,
            delivery_time_days=5,
            status=Offer.Status.ACTIVE
        )

        cls.paused_offer = Offer.objects.create(
            product=product,
            supplier=supplier,
            price=200,
            min_lots=10,
            delivery_time_days=5,
            status=Offer.Status.PAUSED
        )

        cls.archived_offer = Offer.objects.create(
            product=product,
            supplier=supplier,
            price=200,
            min_lots=10,
            delivery_time_days=5,
            status=Offer.Status.ARCHIVED
        )

    def test_active_offers(self):
        active_offers = Offer.objects.active()

        self.assertEqual(active_offers.count(), 1)
        self.assertEqual(
            active_offers.first().pk,
            self.active_offer.pk,
        )

    def test_paused_offers(self):
        paused_offer = Offer.objects.paused()

        self.assertEqual(paused_offer.count(), 1)
        self.assertEqual(
            paused_offer.first().pk,
            self.paused_offer.pk,
        )

    def test_archived_offers(self):
        archived_offer = Offer.objects.archived()

        self.assertEqual(archived_offer.count(), 1)
        self.assertEqual(
            archived_offer.first().pk,
            self.archived_offer.pk,
        )
