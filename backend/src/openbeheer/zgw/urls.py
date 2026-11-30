from django.urls import include, path

from openbeheer.zgw.zaaktype.api.views import (
    ZaakTypeTemplateListView,
    ZaakTypeTemplateView,
)

app_name = "zgw"

urlpatterns = [
    # Templates
    path(
        "template/zaaktype/",
        ZaakTypeTemplateListView.as_view(),
        name="zaaktypetemplate-list",
    ),
    path(
        "template/zaaktype/<uuid:uuid>/",
        ZaakTypeTemplateView.as_view(),
        name="zaaktypetemplate-detail",
    ),
    # ZTC endpoints
    path("service/", include("openbeheer.zgw.services.urls", namespace="services")),
    path(
        "service/<slug:slug>/zaaktypen/",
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
        "service/<slug:slug>/informatieobjecttypen/",
        include(
            "openbeheer.zgw.informatieobjecttypen.urls",
            namespace="informatieobjecttypen",
        ),
    ),
    path(
        "service/<slug:slug>/catalogi/",
        include("openbeheer.zgw.catalogi.urls", namespace="catalogi"),
    ),
    path(
        "selectielijst/resultaten/",
        include("openbeheer.zgw.resultaten.urls", namespace="resultaten"),
    ),
]
