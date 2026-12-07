from django.urls import path

from .api.views import ProductTypeListView

app_name = "api:producten:producttypen"

urlpatterns = [
    path(
        "",
        ProductTypeListView.as_view(),
        name="producttype-list",
    ),
]
