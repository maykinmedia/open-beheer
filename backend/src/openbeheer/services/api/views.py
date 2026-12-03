from django.db.models import QuerySet

from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from zgw_consumers.models import Service

from openbeheer.api.views import MsgspecAPIView
from openbeheer.types import OBOption


class BaseServiceChoicesView(MsgspecAPIView):
    permission_classes = [IsAuthenticated]
    api_types: tuple[str, ...] = ()

    def get_services(self) -> QuerySet[Service]:
        return Service.objects.filter(api_type__in=self.api_types)

    def get(self, request: Request) -> Response:
        services = self.get_services()

        data = [
            OBOption(label=service.label, value=service.slug) for service in services
        ]
        return Response(data)
