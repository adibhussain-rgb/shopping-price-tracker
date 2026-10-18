import requests
from bs4 import BeautifulSoup
from .base import BaseScraper


class FlipkartScraper(BaseScraper):
    PRICE_SELECTOR = "div.v1zwn21n.v1zwn20"

    def fetch(self, url):
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        return self.parse(response.text)

    def parse(self, html):
        soup = BeautifulSoup(html, "html.parser")
        price_tag = soup.select_one(self.PRICE_SELECTOR)

        if price_tag:
            price_text = price_tag.text.replace("₹", "").replace(",", "").strip()
            return {"price": float(price_text), "availability": True}

        if "NOTIFY_ME" in html:
            return {"price": None, "availability": False}

        raise ValueError("Price not found on page")