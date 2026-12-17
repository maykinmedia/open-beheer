from django.urls import path

from .api.views import ProductTypeViewSet

app_name = "api:producten:producttypen"

urlpatterns = [
    path(
        "",
        ProductTypeViewSet.as_view({"get": "list"}),
        name="producttype-list",
    ),
    path(
        "<uuid:uuid>/",
        ProductTypeViewSet.as_view({"get": "retrieve"}),
        name="producttype-detail",
    ),
]
