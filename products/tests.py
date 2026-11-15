from django.test import TestCase
from django.urls import reverse
from products.models import Product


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
