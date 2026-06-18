from django.urls import path
from django.http import JsonResponse
from .views import PedidoListView, ProductosView, PlanesView, ExportCSVView, MetricasSeriesView

urlpatterns = [
    path("pedidos/", PedidoListView.as_view()),
    path("productos/", ProductosView.as_view()),
    path("planes/", PlanesView.as_view()),
    path("pedidos/export.csv/", ExportCSVView.as_view()),
    path("metricas/series/", MetricasSeriesView.as_view()),
    path("ping/", lambda r: JsonResponse({"ok": True, "service": "sinergia"})),
]
