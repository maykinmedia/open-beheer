from django.urls import path

from .api.views import ThemaChoicesView

app_name = "themas"

urlpatterns = [
    path(
        "choices/",
        ThemaChoicesView.as_view(),
        name="choices",
    ),
]
