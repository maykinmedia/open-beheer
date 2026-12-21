from drf_spectacular.utils import extend_schema
from rest_framework.request import Request
from rest_framework.response import Response

from openbeheer.api.views import MsgspecAPIView
from openbeheer.types import ExternalServiceError, OBOption
from openbeheer.utils.decorators import handle_service_errors

from ...client import producttypen_client


class ContentLabelChoicesView(MsgspecAPIView):
    @extend_schema(
        tags=["Contentlabels"],
        summary="Get content label choices",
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
            labels_response = client.ContentLabel.list()

        results = [
            OBOption(label=label.naam, value=label.naam)
            for label in labels_response.results
        ]

        return Response(results)
