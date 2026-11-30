from django.test import TestCase
from Tracker.models import Product, PriceRecord
from Tracker.services import (
    check_price_alert,
    get_best_price_comparison,
    get_current_price,
    get_highest_price,
    get_lowest_price,
    get_price_change,
)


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

    def test_comparison_sorted_cheapest_first(self):
        other = Product.objects.create(
            name="Test Product", url="https://example.com/other", store="reliance digital"
        )
        PriceRecord.objects.create(product=self.product, price=300)
        PriceRecord.objects.create(product=other, price=250)

        result = get_best_price_comparison("Test Product")

        self.assertEqual([r["price"] for r in result], [250, 300])
        self.assertEqual(result[0]["store"], "Reliance Digital")

    def test_comparison_ignores_name_capitalisation(self):
        other = Product.objects.create(
            name="test product", url="https://example.com/other", store="Reliance Digital"
        )
        PriceRecord.objects.create(product=self.product, price=300)
        PriceRecord.objects.create(product=other, price=250)

        result = get_best_price_comparison("Test Product")

        self.assertEqual(len(result), 2)

    def test_comparison_skips_store_without_price(self):
        other = Product.objects.create(
            name="Test Product", url="https://example.com/other", store="Reliance Digital"
        )
        PriceRecord.objects.create(product=other, price=None, availability=False)
        PriceRecord.objects.create(product=self.product, price=300)

        result = get_best_price_comparison("Test Product")

        self.assertEqual(len(result), 1)