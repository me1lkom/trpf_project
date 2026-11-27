from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from offers.models import Offer
from products.models import Product
from suppliers.models import Supplier
from users.models import User


class OfferTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        buyer = User.objects.create(
            name="Тестовый покупатель",
            email="buyer@example.com",
        )

        product = Product.objects.create(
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

    def test_offer_list_shows_only_active(self):
        response = self.client.get(reverse("offers:list"))

        self.assertEqual(response.status_code, 200)

        page_obj = response.context["page_obj"]
        visible_offers = list(page_obj.object_list)

        self.assertEqual(len(visible_offers), 1)
        self.assertEqual(
            visible_offers[0].pk,
            self.active_offer.pk
        )

    def test_offer_detail_available_only_for_active(self):
        active_url = reverse(
            "offers:detail",
            args=[self.active_offer.pk]
        )

        paused_url = reverse(
            "offers:detail",
            args=[self.paused_offer.pk]
        )

        archived_url = reverse(
            "offers:detail",
            args=[self.archived_offer.pk]
        )

        self.assertEqual(
            self.client.get(active_url).status_code, 200
        )

        self.assertEqual(
            self.client.get(paused_url).status_code, 404
        )

        self.assertEqual(
            self.client.get(archived_url).status_code, 404
        )


class OfferCreateTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff_user = get_user_model().objects.create_user(
            username="pr11_staff",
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

        cls.supplier = Supplier.objects.create(
            name="Тестовый поставщик",
            inn="7701234567",
            phone="+79990000000",
            email="test@example.com",
        )

    def setUp(self):
        self.url = reverse("offers:create")
        self.valid_data = {
            "product": self.product.pk,
            "supplier": self.supplier.pk,
            "price": "1500",
            "min_lots": "10",
            "delivery_time_days": "5",
        }

    def test_staff_can_open_create_form(self):
        self.client.force_login(self.staff_user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "offers/offer_form.html",
        )

    def test_staff_can_create_offer(self):
        self.client.force_login(self.staff_user)

        response = self.client.post(
            self.url,
            self.valid_data,
        )

        self.assertEqual(Offer.objects.count(), 1)

        offer = Offer.objects.get()

        self.assertEqual(offer.product, self.product)
        self.assertEqual(offer.supplier, self.supplier)
        self.assertEqual(offer.price, 1500)
        self.assertEqual(offer.min_lots, 10)
        self.assertEqual(offer.delivery_time_days, 5)
        self.assertEqual(offer.status, Offer.Status.ACTIVE)

        self.assertRedirects(
            response,
            reverse(
                "offers:detail",
                kwargs={"offer_id": offer.pk},
            ),
        )

    def test_invalid_values_are_rejected(self):
        self.client.force_login(self.staff_user)

        invalid_cases = [
            ("price", "0"),
            ("price", "-100"),
            ("min_lots", "0"),
            ("min_lots", "-5"),
        ]

        for field, value in invalid_cases:
            with self.subTest(field=field, value=value):
                data = {
                    **self.valid_data,
                    field: value,
                }

                response = self.client.post(
                    self.url,
                    data,
                )

                self.assertEqual(response.status_code, 200)
                self.assertIn(
                    field,
                    response.context["form"].errors,
                )
                self.assertEqual(Offer.objects.count(), 0)


class OfferUpdateArchiveTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff_user = get_user_model().objects.create_user(
            username="pr11_staff_update",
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

        cls.supplier = Supplier.objects.create(
            name="Тестовый поставщик",
            inn="7701234567",
            phone="+79990000000",
            email="test@example.com",
        )

        cls.offer = Offer.objects.create(
            product=cls.product,
            supplier=cls.supplier,
            price=1500,
            min_lots=10,
            delivery_time_days=5,
        )

    def setUp(self):
        self.client.force_login(self.staff_user)

        self.edit_url = reverse(
            "offers:update",
            args=[self.offer.pk],
        )

        self.archive_url = reverse(
            "offers:archive",
            args=[self.offer.pk],
        )

        self.valid_data = {
            "product": self.product.pk,
            "supplier": self.supplier.pk,
            "price": "1700",
            "min_lots": "10",
            "delivery_time_days": "3",
        }

    def test_edit_form(self):
        response = self.client.get(self.edit_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "offers/offer_form.html",
        )

        form = response.context["form"]

        self.assertEqual(form.instance.pk, self.offer.pk)
        self.assertEqual(form.initial["price"], 1500)

    def test_edit_offer(self):
        response = self.client.post(
            self.edit_url,
            self.valid_data,
        )

        self.offer.refresh_from_db()

        self.assertEqual(Offer.objects.count(), 1)
        self.assertEqual(self.offer.price, 1700)
        self.assertEqual(self.offer.min_lots, 10)
        self.assertEqual(self.offer.delivery_time_days, 3)
        self.assertEqual(self.offer.status, Offer.Status.ACTIVE)

        self.assertRedirects(
            response,
            reverse(
                "offers:detail",
                args=[self.offer.pk],
            ),
        )

    def test_invalid_edit(self):
        invalid_cases = [
            ("price", "0"),
            ("price", "-100"),
            ("min_lots", "0"),
            ("min_lots", "-5"),
        ]

        for field, value in invalid_cases:
            with self.subTest(field=field, value=value):
                data = {
                    **self.valid_data,
                    field: value,
                }

                response = self.client.post(
                    self.edit_url,
                    data,
                )

                self.assertEqual(response.status_code, 200)
                self.assertIn(
                    field,
                    response.context["form"].errors,
                )

                self.offer.refresh_from_db()

                self.assertEqual(self.offer.price, 1500)
                self.assertEqual(self.offer.min_lots, 10)
                self.assertEqual(Offer.objects.count(), 1)

    def test_archive_offer(self):
        response = self.client.post(self.archive_url)

        self.offer.refresh_from_db()

        self.assertEqual(Offer.objects.count(), 1)
        self.assertEqual(
            self.offer.status,
            Offer.Status.ARCHIVED,
        )

        self.assertRedirects(
            response,
            reverse("offers:list"),
        )

        detail_url = reverse(
            "offers:detail",
            args=[self.offer.pk],
        )

        self.assertEqual(
            self.client.get(detail_url).status_code,
            404,
        )

    def test_archive_requires_post(self):
        response = self.client.get(self.archive_url)

        self.assertEqual(response.status_code, 405)

        self.offer.refresh_from_db()

        self.assertEqual(
            self.offer.status,
            Offer.Status.ACTIVE,
        )

    def test_archived_offer_is_not_editable(self):
        Offer.objects.filter(
            pk=self.offer.pk,
        ).update(status=Offer.Status.ARCHIVED)

        edit_response = self.client.get(self.edit_url)
        archive_response = self.client.post(self.archive_url)

        self.assertEqual(edit_response.status_code, 404)
        self.assertEqual(archive_response.status_code, 404)
