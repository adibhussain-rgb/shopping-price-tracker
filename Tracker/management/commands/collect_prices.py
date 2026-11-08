import logging
from django.core.management.base import BaseCommand
from Tracker.models import Product
from Tracker.services import collect_price

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Collect prices for all active products once, then exit"

    def handle(self, *args, **options):
        products = Product.objects.filter(is_active=True)
        logger.info("Collecting prices for %d products", products.count())
        for product in products:
            try:
                collect_price(product)
            except Exception:
                logger.exception("Failed to collect price for %s", product.name)
        self.stdout.write("Collection finished.")