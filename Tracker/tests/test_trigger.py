from unittest.mock import patch

from django.test import TestCase, override_settings


@override_settings(COLLECTION_TOKEN="secret")
class TriggerCollectionTests(TestCase):
    def test_rejects_missing_token(self):
        response = self.client.post("/internal/collect/")
        self.assertEqual(response.status_code, 403)

    def test_rejects_wrong_token(self):
        response = self.client.post("/internal/collect/", HTTP_AUTHORIZATION="Bearer wrong")
        self.assertEqual(response.status_code, 403)

    def test_rejects_get_requests(self):
        response = self.client.get("/internal/collect/", HTTP_AUTHORIZATION="Bearer secret")
        self.assertEqual(response.status_code, 405)

    @patch("Tracker.views.threading.Thread")
    def test_valid_token_starts_collection(self, mock_thread):
        response = self.client.post("/internal/collect/", HTTP_AUTHORIZATION="Bearer secret")
        self.assertEqual(response.status_code, 202)
        mock_thread.return_value.start.assert_called_once()
class HealthTests(TestCase):
    def test_healthz_returns_ok(self):
        response = self.client.get("/healthz/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b"ok")