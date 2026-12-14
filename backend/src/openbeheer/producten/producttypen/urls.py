from django.urls import path

from .api.views import ProductTypeDetailView, ProductTypeListView

app_name = "api:producten:producttypen"

urlpatterns = [
    path(
        "",
        ProductTypeListView.as_view(),
        name="producttype-list",
    ),
    path(
        "<uuid:uuid>/",
        ProductTypeDetailView.as_view(),
        name="producttype-detail",
    ),
]
