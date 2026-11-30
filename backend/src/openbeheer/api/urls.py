from django.urls import include, path

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularJSONAPIView,
    SpectacularRedocView,
)

from openbeheer.accounts.api.views import WhoAmIView
from openbeheer.config.api.views import OIDCInfoView
from openbeheer.health_checks.api.views import HealthChecksView
from openbeheer.zgw.zaaktype.api import (
    ZaakTypeTemplateListView,
    ZaakTypeTemplateView,
)

app_name = "api"

urlpatterns = [
    # API documentation
    path(
        "docs/",
        SpectacularRedocView.as_view(url_name="api:api-schema-json"),
        name="api-docs",
    ),
    path(
        "v1/",
        include(
            [
                path(
                    "",
                    SpectacularJSONAPIView.as_view(schema=None),
                    name="api-schema-json",
                ),
                path("schema/", SpectacularAPIView.as_view(schema=None), name="schema"),
            ]
        ),
    ),
    # Authentication
    path(
        "v1/auth/",
        include("openbeheer.api.authentication.urls", namespace="authentication"),
    ),
    # Templates
    path(
        "v1/template/zaaktype/",
        ZaakTypeTemplateListView.as_view(),
        name="zaaktypetemplate-list",
    ),
    path(
        "v1/template/zaaktype/<uuid:uuid>/",
        ZaakTypeTemplateView.as_view(),
        name="zaaktypetemplate-detail",
    ),
    # ZTC endpoints
    path("v1/service/", include("openbeheer.zgw.services.urls", namespace="services")),
    path(
        "v1/service/<slug:slug>/zaaktypen/",
        include(
            [
                path(
                    "", include("openbeheer.zgw.zaaktype.urls", namespace="zaaktypen")
                ),
                path(
                    "<uuid:zaaktype>/",
                    include(
                        [
                            path(
                                "besluittypen/",
                                include(
                                    "openbeheer.zgw.besluittypen.urls",
                                    namespace="besluittypen",
                                ),
                            ),
                            path(
                                "eigenschappen/",
                                include(
                                    "openbeheer.zgw.eigenschappen.urls",
                                    namespace="eigenschappen",
                                ),
                            ),
                            path(
                                "resultaattypen/",
                                include(
                                    "openbeheer.zgw.resultaattypen.urls",
                                    namespace="resultaattypen",
                                ),
                            ),
                            path(
                                "roltypen/",
                                include(
                                    "openbeheer.zgw.roltypen.urls",
                                    namespace="roltypen",
                                ),
                            ),
                            path(
                                "statustypen/",
                                include(
                                    "openbeheer.zgw.statustypen.urls",
                                    namespace="statustypen",
                                ),
                            ),
                            path(
                                "zaakobjecttypen/",
                                include(
                                    "openbeheer.zgw.zaakobjecttypen.urls",
                                    namespace="zaakobjecttypen",
                                ),
                            ),
                            path(
                                "zaaktypeinformatieobjecttypen/",
                                include(
                                    "openbeheer.zgw.zaaktypeinformatieobjecttypen.urls",
                                    namespace="zaaktype-informatieobjecttypen",
                                ),
                            ),
                        ]
                    ),
                ),
            ]
        ),
    ),
    path(
        "v1/service/<slug:slug>/informatieobjecttypen/",
        include(
            "openbeheer.zgw.informatieobjecttypen.urls",
            namespace="informatieobjecttypen",
        ),
    ),
    path(
        "v1/service/<slug:slug>/catalogi/",
        include("openbeheer.zgw.catalogi.urls", namespace="catalogi"),
    ),
    path(
        "v1/selectielijst/resultaten/",
        include("openbeheer.zgw.resultaten.urls", namespace="resultaten"),
    ),
    # Other endpoints
    path(
        "v1/",
        include(
            [
                path("whoami/", WhoAmIView.as_view(), name="whoami"),
                path(
                    "health-checks/", HealthChecksView.as_view(), name="health-checks"
                ),
                path("oidc-info/", OIDCInfoView.as_view(), name="oidc-info"),
            ]
        ),
    ),
]
