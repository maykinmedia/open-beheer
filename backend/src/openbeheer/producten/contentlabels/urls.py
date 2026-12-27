from django.urls import path

from .api.views import ContentLabelChoicesView

app_name = "contentlabels"

urlpatterns = [
    path(
        "choices/",
        ContentLabelChoicesView.as_view(),
        name="choices",
    ),
]
