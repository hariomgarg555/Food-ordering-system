from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from django.urls import reverse

from .models import Cart, Category, FoodItem, Order, OrderItem


class FosappModelsTests(TestCase):
    def setUp(self):
        self.user_model = get_user_model()
        self.user = self.user_model.objects.create_user(
            username="testuser",
            password="testpass123",
            email="test@example.com",
            user_type="2",
            mobilenumber="9999999999",
        )
        self.category = Category.objects.create(name="Veg", description="")

        # Minimal valid image payload; does not need to be a real image for ImageField url generation.
        self.image = SimpleUploadedFile(
            "test.jpg",
            b"\xff\xd8\xff\xe0" + b"0" * 1024,
            content_type="image/jpeg",
        )

        self.food = FoodItem.objects.create(
            name="Paneer",
            foodtype="Vegetarian",
            description="Tasty",
            price=Decimal("100.00"),
            image=self.image,
            is_available=True,
            category=self.category,
        )

    def test_cart_total_price_adds_delivery_fee(self):
        cart = Cart.objects.create(user=self.user, food_item=self.food, quantity=3)
        # total_price() = quantity * (food_item.price + 200)
        self.assertEqual(cart.total_price(), Decimal("3") * (Decimal("100.00") + Decimal("200.00")))

    def test_orderitem_get_total_adds_delivery_fee(self):
        # OrderItem.get_total() = quantity * (price + 200)
        order = Order.objects.create(
            user=self.user,
            total_amount=Decimal("0.00"),
            status="Pending",
            billing_address="A",
            delivery_address="B",
            modeofpayment="COD",
        )
        oi = OrderItem.objects.create(order=order, food_item=self.food, quantity=2, price=Decimal("50.00"))
        self.assertEqual(oi.get_total(), Decimal("2") * (Decimal("50.00") + Decimal("200.00")))

    def test_order_save_generates_order_number_when_missing(self):
        order = Order.objects.create(
            user=self.user,
            total_amount=Decimal("10.00"),
            status="Pending",
            billing_address="A",
            delivery_address="B",
            modeofpayment="COD",
            order_number=None,
        )
        self.assertIsNotNone(order.order_number)
        self.assertTrue(order.order_number.startswith("ORD"))


class FosappViewsTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_team_page_loads_and_contains_expected_keys(self):
        resp = self.client.get(reverse("team"))
        self.assertEqual(resp.status_code, 200)

        # Verify template context.
        team_members = resp.context.get("team_members")
        self.assertIsInstance(team_members, list)
        self.assertGreaterEqual(len(team_members), 1)

        required_keys = {"name", "gmail", "college_name", "session", "section", "roll_number", "linkedin"}
        self.assertTrue(required_keys.issubset(team_members[0].keys()))


class FosappImageFieldTests(TestCase):
    def test_fooditem_image_url_uses_media_url(self):
        user_model = get_user_model()
        user = user_model.objects.create_user(
            username="imguser",
            password="testpass123",
            email="img@example.com",
            user_type="2",
            mobilenumber="8888888888",
        )

        category = Category.objects.create(name="Veg", description="")
        image = SimpleUploadedFile(
            "test.jpg",
            b"\xff\xd8\xff\xe0" + b"1" * 512,
            content_type="image/jpeg",
        )

        food = FoodItem.objects.create(
            name="Item",
            foodtype="Vegetarian",
            description="Desc",
            price=Decimal("10.00"),
            image=image,
            is_available=True,
            category=category,
        )

        # The URL should be buildable; exact path depends on storage backend.
        self.assertTrue(food.image.url.startswith("/media/"))

