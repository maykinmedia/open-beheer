from uuid import UUID

from django.conf import settings

from drf_spectacular.utils import extend_schema
from maykin_api_clients.contrib.open_product import ProductTypeParams
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from openbeheer.types import ExternalServiceError
from openbeheer.utils.decorators import handle_service_errors

from ...api.metadata import get_fields_with_filter_values
from ...api.pagination import build_pagination
from ...client import producttypen_client
from .metadata import PRODUCTTYPE_LIST_FIELDS
from .serializers import (
    ProductTypeDetailSerializer,
    ProductTypeListSerializer,
    ProductTypeQuerySerializer,
)


class ProductTypeListView(APIView):
    serializer_class = ProductTypeListSerializer

    @extend_schema(
        tags=["Producttypen"],
        summary="List producttypen",
        parameters=[ProductTypeQuerySerializer],
        responses={
            200: ProductTypeListSerializer,
            404: ExternalServiceError,
            502: ExternalServiceError,
            503: ExternalServiceError,
            504: ExternalServiceError,
        },
    )
    @handle_service_errors
    def get(self, request: Request) -> Response:
        # build query params
        query = ProductTypeQuerySerializer(data=request.query_params.dict())
        query.is_valid(raise_exception=True)
        filters = query.validated_data

        # request API
        params = ProductTypeParams(**filters, page_size=settings.PAGE_SIZE)
        with producttypen_client() as client:
            producttype_response = client.ProductType.list(params=params)

        # transform response
        data = {
            "fields": get_fields_with_filter_values(PRODUCTTYPE_LIST_FIELDS, filters),
            "pagination": build_pagination(
                request,
                producttype_response,
                page=filters["page"],
                page_size=settings.PAGE_SIZE,
            ),
            "results": producttype_response.results,
        }
        return Response(self.serializer_class(data).data)


class ProductTypeDetailView(APIView):
    serializer_class = ProductTypeDetailSerializer

    @extend_schema(
        tags=["Producttypen"],
        summary="Retrieve a producttype",
        responses={
            200: ProductTypeDetailSerializer,
            404: ExternalServiceError,
            502: ExternalServiceError,
            503: ExternalServiceError,
            504: ExternalServiceError,
        },
    )
    @handle_service_errors
    def get(self, request: Request, uuid: UUID) -> Response:
        with producttypen_client() as client:
            producttype_response = client.ProductType.retrieve(uuid=uuid)

        return Response(self.serializer_class(producttype_response).data)
