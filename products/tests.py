from django.test import TestCase
from django.urls import reverse

from products.models import Product
from offers.models import Offer
from suppliers.models import Supplier


class ProductContextProcessorTests(TestCase):
    def test_products_count_in_context(self):
        Product.objects.create(
            name="Бумага А4",
            description="Бумага для печати",
            country="Россия"
        )

        Product.objects.create(
            name="Ручка",
            description="Шариковая ручка",
            country="Китай"
        )

        response = self.client.get(reverse("products:list"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.context["products_count"], 2
        )
        self.assertEqual(
            response.context["site_name"],
            "Сравнение предложений поставщиков"
        )


class ProductViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.product = Product.objects.create(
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
            product=cls.product,
            supplier=supplier,
            price=100,
            min_lots=10,
            delivery_time_days=5,
            status=Offer.Status.ACTIVE
        )

        Offer.objects.create(
            product=cls.product,
            supplier=supplier,
            price=50,
            min_lots=10,
            delivery_time_days=5,
            status=Offer.Status.PAUSED
        )

        Offer.objects.create(
            product=cls.product,
            supplier=supplier,
            price=200,
            min_lots=10,
            delivery_time_days=5,
            status=Offer.Status.ARCHIVED
        )

    def test_product_detail_shows_only_active_offers(self):
        response = self.client.get(
            self.product.get_absolute_url()
        )

        self.assertEqual(response.status_code, 200)

        offers = list(response.context["offers"])

        self.assertEqual(len(offers), 1)
        self.assertEqual(
            offers[0].pk,
            self.active_offer.pk
        )

        price_stat = response.context["price_stat"]

        self.assertEqual(price_stat["min_price"], 100)
        self.assertEqual(price_stat["max_price"], 100)
        self.assertEqual(price_stat["avg_price"], 100)

    def test_product_detail_returns_404_for_unknown_slug(self):
        url = reverse(
            "products:detail",
            kwargs={"slug": "nesushchestvuyushchiy-tovar"}
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 404)
