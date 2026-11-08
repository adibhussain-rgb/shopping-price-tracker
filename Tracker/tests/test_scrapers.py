from django.test import TestCase
from Tracker.scrapper.flipkart import FlipkartScraper
from Tracker.scrapper.structured import StructuredDataScraper

IN_STOCK_HTML = """
<html><body>
<div class="v1zwn21n v1zwn20 _1psv1zeb9 _1psv1ze0">₹1,186</div>
</body></html>
"""


class FlipkartScraperTests(TestCase):
    def setUp(self):
        self.scraper = FlipkartScraper()

    def test_parses_price_when_in_stock(self):
        result = self.scraper.parse(IN_STOCK_HTML)
        self.assertEqual(result["price"], 1186.0)
        self.assertTrue(result["availability"])

    def test_detects_out_of_stock_page(self):
        with open("Tracker/tests/fixtures/flipkart_out_of_stock.html", encoding="utf-8") as f:
            html = f.read()
        result = self.scraper.parse(html)
        self.assertIsNone(result["price"])
        self.assertFalse(result["availability"])

    def test_raises_error_on_unrecognised_page(self):
        with self.assertRaises(ValueError):
            self.scraper.parse("<html><body>nothing useful</body></html>")


def _page(price, availability):
    return f"""
    <html><head><script type="application/ld+json">
    {{"@context": "https://schema.org", "@type": "Product", "name": "Test",
      "offers": {{"@type": "Offer", "price": "{price}", "priceCurrency": "INR",
                 "availability": "https://schema.org/{availability}"}}}}
    </script></head></html>
    """


class StructuredDataScraperTests(TestCase):
    def setUp(self):
        self.scraper = StructuredDataScraper()

    def test_parses_in_stock_price(self):
        result = self.scraper.parse(_page("1,299.00", "InStock"))
        self.assertEqual(result["price"], 1299.0)
        self.assertTrue(result["availability"])

    def test_out_of_stock_has_no_price(self):
        result = self.scraper.parse(_page("1299", "OutOfStock"))
        self.assertIsNone(result["price"])
        self.assertFalse(result["availability"])

    def test_raises_when_no_product_data(self):
        with self.assertRaises(ValueError):
            self.scraper.parse("<html><body>nothing here</body></html>")