from drf_spectacular.utils import extend_schema
from rest_framework.request import Request
from rest_framework.response import Response

from openbeheer.api.views import MsgspecAPIView
from openbeheer.clients import iter_pages
from openbeheer.types import ExternalServiceError, OBOption
from openbeheer.utils.decorators import handle_service_errors

from ...client import producttypen_client


class ThemaChoicesView(MsgspecAPIView):
    @extend_schema(
        tags=["Themas"],
        summary="Get thema choices",
        responses={
            200: list[OBOption[str]],
            502: ExternalServiceError,
            503: ExternalServiceError,
            504: ExternalServiceError,
        },
    )
    @handle_service_errors
    def get(self, request: Request) -> Response:
        with producttypen_client() as client:
            themas_response = client.Thema.list()

        results = [
            OBOption(label=thema.naam, value=thema.uuid)
            for thema in iter_pages(client, themas_response)
        ]

        return Response(results)
