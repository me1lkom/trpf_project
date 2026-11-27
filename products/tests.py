from django.test import TestCase
from django.urls import reverse

from products.models import Product
from offers.models import Offer
from suppliers.models import Supplier
from users.models import User

import tempfile
from io import BytesIO

from PIL import Image
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings


class ProductContextProcessorTests(TestCase):
    def test_products_count_in_context(self):
        buyer = User.objects.create(
            name="Тестовый покупатель",
            email="buyer@example.com",
        )

        Product.objects.create(
            name="Бумага А4",
            description="Бумага для печати",
            country="Россия",
            buyer_user=buyer,
        )

        Product.objects.create(
            name="Ручка",
            description="Шариковая ручка",
            country="Китай",
            buyer_user=buyer,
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
        buyer = User.objects.create(
            name="Тестовый покупатель",
            email="buyer@example.com",
        )

        cls.product = Product.objects.create(
            name="Тестовый товар",
            description="Описание",
            country="Россия",
            buyer_user=buyer,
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


class ProductImageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff_user = get_user_model().objects.create_user(
            username="pr11_product_staff",
            password="test_password_123",
            is_staff=True,
        )
        buyer = User.objects.create(
            name="Тестовый покупатель",
            email="buyer@example.com",
        )

        cls.product = Product.objects.create(
            name="Тестовый товар",
            description="Описание",
            country="Россия",
            buyer_user=buyer,
        )

    def setUp(self):
        self.client.force_login(self.staff_user)

        self.url = reverse(
            "products:update",
            args=[self.product.slug],
        )

        self.valid_data = {
            "name": self.product.name,
            "description": self.product.description,
            "country": self.product.country,
            "buyer_user": self.product.buyer_user_id,
            "buyer_supplier": "",
        }

        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        media_settings = override_settings(
            MEDIA_ROOT=self.temp_dir.name,
        )
        media_settings.enable()
        self.addCleanup(media_settings.disable)

    def test_edit_form(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "products/product_form.html",
        )

        self.assertIn(
            "image",
            response.context["form"].fields,
        )
        self.assertContains(
            response,
            'enctype="multipart/form-data"',
        )

    def test_upload_image(self):
        buffer = BytesIO()

        image = Image.new("RGB", (10, 10), "white")
        image.save(buffer, format="PNG")

        uploaded_file = SimpleUploadedFile(
            "test.png",
            buffer.getvalue(),
            content_type="image/png",
        )

        response = self.client.post(
            self.url,
            {
                **self.valid_data,
                "image": uploaded_file,
            },
        )

        self.assertRedirects(
            response,
            self.product.get_absolute_url(),
        )

        self.product.refresh_from_db()

        self.assertTrue(
            self.product.image.name.startswith("products/")
        )
        self.assertTrue(
            self.product.image.storage.exists(
                self.product.image.name
            )
        )

        detail_response = self.client.get(
            self.product.get_absolute_url()
        )

        self.assertContains(
            detail_response,
            self.product.image.url,
        )

    def test_invalid_image(self):
        uploaded_file = SimpleUploadedFile(
            "test.txt",
            b"This is not an image",
            content_type="text/plain",
        )

        response = self.client.post(
            self.url,
            {
                **self.valid_data,
                "image": uploaded_file,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "image",
            response.context["form"].errors,
        )

        self.product.refresh_from_db()
        self.assertFalse(self.product.image)

    def test_product_without_image(self):
        response = self.client.get(
            self.product.get_absolute_url()
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "Изображение товара не загружено.",
        )
