import json
import requests
from bs4 import BeautifulSoup
from .base import BaseScraper


class StructuredDataScraper(BaseScraper):
    """Reads price and stock from the schema.org Product data many shops embed."""

    def fetch(self, url):
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        return self.parse(response.text)

    def parse(self, html):
        soup = BeautifulSoup(html, "html.parser")
        offer = self._find_offer(soup)
        if offer is None:
            raise ValueError("No product price data found on page")

        availability = offer.get("availability")
        in_stock = True if availability is None else "InStock" in str(availability)
        if not in_stock:
            return {"price": None, "availability": False}

        price = offer.get("price", offer.get("lowPrice"))
        if price in (None, ""):
            raise ValueError("Product data has no price")

        return {"price": float(str(price).replace(",", "")), "availability": True}

    def _find_offer(self, soup):
        for script in soup.find_all("script", type="application/ld+json"):
            try:
                data = json.loads(script.get_text())
            except json.JSONDecodeError:
                continue
            for node in self._iter_nodes(data):
                if self._is_product(node):
                    offers = node.get("offers")
                    if isinstance(offers, list):
                        offers = offers[0] if offers else None
                    if isinstance(offers, dict):
                        return offers
        return None

    def _iter_nodes(self, data):
        if isinstance(data, dict):
            yield data
            for value in data.values():
                yield from self._iter_nodes(value)
        elif isinstance(data, list):
            for item in data:
                yield from self._iter_nodes(item)

    def _is_product(self, node):
        node_type = node.get("@type")
        types = node_type if isinstance(node_type, list) else [node_type]
        return "Product" in types