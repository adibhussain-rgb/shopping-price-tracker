from django.test import TestCase
from Tracker.models import Product, PriceRecord
from Tracker.services import get_current_price, get_lowest_price, get_highest_price, get_price_change, check_price_alert


class ServicesTests(TestCase):
    def setUp(self):
        self.product = Product.objects.create(
            name="Test Product",
            url="https://example.com/product",
            store="Flipkart",
            target_price=200,
        )

    def test_current_price_returns_latest(self):
        PriceRecord.objects.create(product=self.product, price=300)
        PriceRecord.objects.create(product=self.product, price=250)

        self.assertEqual(get_current_price(self.product), 250)

    def test_lowest_and_highest_price(self):
        PriceRecord.objects.create(product=self.product, price=300)
        PriceRecord.objects.create(product=self.product, price=150)
        PriceRecord.objects.create(product=self.product, price=220)

        self.assertEqual(get_lowest_price(self.product), 150)
        self.assertEqual(get_highest_price(self.product), 300)

    def test_price_change(self):
        PriceRecord.objects.create(product=self.product, price=300)
        PriceRecord.objects.create(product=self.product, price=250)

        self.assertEqual(get_price_change(self.product), -50)

    def test_price_change_with_insufficient_data(self):
        PriceRecord.objects.create(product=self.product, price=300)

        self.assertIsNone(get_price_change(self.product))

    def test_price_alert_triggers_when_below_target(self):
        PriceRecord.objects.create(product=self.product, price=150)

        self.assertTrue(check_price_alert(self.product))

    def test_price_alert_does_not_trigger_above_target(self):
        PriceRecord.objects.create(product=self.product, price=250)

        self.assertFalse(check_price_alert(self.product))