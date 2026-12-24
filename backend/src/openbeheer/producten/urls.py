from django.urls import include, path

app_name = "producten"

urlpatterns = [
    path(
        "producttypen/",
        include("openbeheer.producten.producttypen.urls", namespace="producttypen"),
    ),
    path(
        "contentlabels/",
        include("openbeheer.producten.contentlabels.urls", namespace="contentlabels"),
    ),
    path(
        "themas/",
        include("openbeheer.producten.themas.urls", namespace="themas"),
    ),
]
