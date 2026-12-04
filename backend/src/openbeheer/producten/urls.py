from django.urls import include, path

app_name = "producten"

urlpatterns = [
    # ProductTypen endpoints
    path(
        "service/", include("openbeheer.producten.services.urls", namespace="services")
    ),
]
