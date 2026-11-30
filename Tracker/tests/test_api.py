from unittest.mock import patch

from rest_framework import status
from rest_framework.test import APITestCase

from Tracker.models import Product, PriceRecord


class ProductAPITests(APITestCase):
    def setUp(self):
        self.product = Product.objects.create(
            name="Test Product",
            url="https://example.com/product",
            store="Flipkart",
        )
        PriceRecord.objects.create(product=self.product, price=199)

    def test_list_products(self):
        response = self.client.get("/api/products/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    @patch("Tracker.views.collect_price")
    def test_create_product(self, mock_collect):
        data = {
            "name": "New Product",
            "url": "https://example.com/new",
            "store": "Amazon",
        }
        response = self.client.post("/api/products/", data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Product.objects.count(), 2)

    def test_product_history_returns_stats(self):
        response = self.client.get(f"/api/products/{self.product.id}/history/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(float(response.data["current_price"]), 199)

    def test_delete_product(self):
        response = self.client.delete(f"/api/products/{self.product.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Product.objects.count(), 0)

    @patch("Tracker.views.collect_price")
    def test_create_product_collects_first_price(self, mock_collect):
        data = {"name": "New", "url": "https://example.com/new", "store": "Flipkart"}
        response = self.client.post("/api/products/", data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        mock_collect.assert_called_once()

    @patch("Tracker.views.collect_price", side_effect=Exception("boom"))
    def test_create_product_survives_collection_failure(self, mock_collect):
        data = {"name": "New", "url": "https://example.com/new", "store": "Flipkart"}
        response = self.client.post("/api/products/", data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Product.objects.count(), 2)