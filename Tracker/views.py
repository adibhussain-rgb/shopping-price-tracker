import logging
import secrets
import threading

from django.conf import settings
from django.core.management import call_command
from django.db import connections
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from rest_framework import generics
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Product, PriceRecord
from .serializers import ProductSerializer, PriceRecordSerializer
from .services import (
    collect_price,
    get_best_price_comparison,
    get_current_price,
    get_highest_price,
    get_lowest_price,
    get_price_change,
)

logger = logging.getLogger(__name__)


class ProductListCreateView(generics.ListCreateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    def perform_create(self, serializer):
        product = serializer.save()
        try:
            collect_price(product)
        except Exception:
            logger.exception("First price collection failed for %s", product.name)


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


@api_view(["GET"])
def product_history(request, pk):
    product = get_object_or_404(Product, pk=pk)
    records = PriceRecord.objects.filter(product=product).order_by("collected_at")
    serializer = PriceRecordSerializer(records, many=True)

    return Response({
        "current_price": get_current_price(product),
        "lowest_price": get_lowest_price(product),
        "highest_price": get_highest_price(product),
        "price_change": get_price_change(product),
        "history": serializer.data,
    })


@api_view(["GET"])
def product_comparison(request, pk):
    product = get_object_or_404(Product, pk=pk)
    comparison = get_best_price_comparison(product.name)
    return Response({"comparison": comparison})


def product_list_page(request):
    return render(request, "Tracker/index.html")


def product_detail_page(request, pk):
    return render(request, "Tracker/detail.html", {"product_id": pk})
def healthz(request):
    return HttpResponse("ok", content_type="text/plain")

def _run_collection():
    try:
        call_command("collect_prices")
    finally:
        connections.close_all()


@csrf_exempt
@require_POST
def trigger_collection(request):
    token = settings.COLLECTION_TOKEN
    supplied = request.headers.get("Authorization", "").removeprefix("Bearer ")
    if not token or not secrets.compare_digest(supplied, token):
        return JsonResponse({"error": "forbidden"}, status=403)

    threading.Thread(target=_run_collection, daemon=True).start()
    return JsonResponse({"status": "started"}, status=202)