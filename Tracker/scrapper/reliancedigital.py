from .structured import StructuredDataScraper


class RelianceDigitalScraper(StructuredDataScraper):
    """Reliance Digital product pages carry schema.org data, so the shared scraper is enough."""