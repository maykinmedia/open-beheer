from django.urls import include, path

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularJSONAPIView,
    SpectacularRedocView,
)

from openbeheer.accounts.api.views import WhoAmIView
from openbeheer.config.api.views import OIDCInfoView
from openbeheer.health_checks.api.views import HealthChecksView

app_name = "api"

urlpatterns = [
    # API documentation
    path(
        "docs/",
        SpectacularRedocView.as_view(url_name="api:api-schema-json"),
        name="api-docs",
    ),
    path(
        "v2/",
        include(
            [
                # OAS
                path(
                    "",
                    SpectacularJSONAPIView.as_view(schema=None),
                    name="api-schema-json",
                ),
                path("schema/", SpectacularAPIView.as_view(schema=None), name="schema"),
                # Authentication
                path(
                    "auth/",
                    include(
                        "openbeheer.api.authentication.urls", namespace="authentication"
                    ),
                ),
                # Domain-specific APIs
                path(
                    "zgw/",
                    include("openbeheer.zgw.urls", namespace="zgw"),
                ),
                path(
                    "producten/",
                    include("openbeheer.producten.urls", namespace="producten"),
                ),
                # Other endpoints
                path("whoami/", WhoAmIView.as_view(), name="whoami"),
                path(
                    "health-checks/", HealthChecksView.as_view(), name="health-checks"
                ),
                path("oidc-info/", OIDCInfoView.as_view(), name="oidc-info"),
            ]
        ),
    ),
]
