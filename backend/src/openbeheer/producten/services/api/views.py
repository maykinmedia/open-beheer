from django.utils.translation import gettext_lazy as _

from drf_spectacular.utils import extend_schema, extend_schema_view
from zgw_consumers.constants import APITypes

from openbeheer.services.api.views import BaseServiceChoicesView
from openbeheer.types import OBOption


@extend_schema_view(
    get=extend_schema(
        tags=["Producttypen"],
        summary=_("Get Product typen API choices"),
        description=_(
            "Get the available Open Product producttypen APIs. The value is the slug of the configured service, "
            "while the label is the name of the service."
        ),
        responses={"200": list[OBOption[str]]},
    )
)
class ServiceChoicesView(BaseServiceChoicesView):
    api_types = (APITypes.ptc,)
