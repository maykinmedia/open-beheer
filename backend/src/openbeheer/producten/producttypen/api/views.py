from uuid import UUID

from django.conf import settings

import msgspec
from drf_spectacular.utils import extend_schema
from maykin_api_clients.contrib.open_product import ProductTypeCreate, ProductTypeParams
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from openbeheer.api.drf_spectacular.schema import MsgSpecFilterBackend
from openbeheer.types import ExternalServiceError, InvalidParam, OBError
from openbeheer.utils.decorators import handle_service_errors
from openbeheer.utils.errors import field_name_of_error

from ...api.metadata import get_fields_with_filter_values
from ...api.pagination import build_pagination
from ...client import producttypen_client
from .metadata import PRODUCTTYPE_LIST_FIELDS
from .types import (
    BaseProductType,
    ProductTypeCreateRequest,
    ProductTypeDetail,
    ProductTypeDetailResponse,
    ProductTypeList,
    ProductTypeQuery,
)


class ProductTypeViewSet(ViewSet):
    filter_backends = (MsgSpecFilterBackend,)
    query_type = ProductTypeQuery
    serializer_class = None
    lookup_field = "uuid"
    lookup_value_converter = "uuid"

    @extend_schema(
        tags=["Producttypen"],
        summary="List producttypen",
        filters=True,
        responses={
            200: ProductTypeList,
            400: OBError,
            404: ExternalServiceError,
            502: ExternalServiceError,
            503: ExternalServiceError,
            504: ExternalServiceError,
        },
    )
    @handle_service_errors
    def list(self, request: Request) -> Response:
        # build query params
        try:
            query = msgspec.convert(
                {"page": "1", **request.query_params.dict()},
                type=self.query_type,
                strict=False,
            )
        except msgspec.ValidationError as exc:
            error_result = OBError(
                code="invalid",
                status=400,
                title="Invalid input.",
                detail="",
                invalid_params=[
                    InvalidParam(
                        name=field_name_of_error(exc),
                        code="invalid",
                        reason=str(exc).split(" - at ")[0],
                    )
                ],
                instance="",
            )
            return Response(data=msgspec.to_builtins(error_result), status=400)

        # unfortunately we can't use msgspec.convert to convert directly
        # ProductTypeQuery to ProductTypeParams, because it doesn't work
        # correctly if the value is UNSET, so we need to remove them first.
        filters = {
            name: value
            for name, value in msgspec.structs.asdict(query).items()
            if value is not msgspec.UNSET
        }

        # request API
        params = ProductTypeParams(**filters, page_size=settings.PAGE_SIZE)
        with producttypen_client() as client:
            producttype_response = client.ProductType.list(params=params)

        # transform response
        results = [
            msgspec.convert(producttype, BaseProductType, from_attributes=True)
            for producttype in producttype_response.results
        ]
        data = ProductTypeList(
            fields=get_fields_with_filter_values(PRODUCTTYPE_LIST_FIELDS, filters),
            pagination=build_pagination(
                request,
                producttype_response,
                page=filters["page"],
                page_size=settings.PAGE_SIZE,
            ),
            results=results,
        )
        return Response(msgspec.to_builtins(data))

    @extend_schema(
        tags=["Producttypen"],
        summary="Retrieve a producttype",
        responses={
            200: ProductTypeDetailResponse,
            404: ExternalServiceError,
            502: ExternalServiceError,
            503: ExternalServiceError,
            504: ExternalServiceError,
        },
    )
    @handle_service_errors
    def retrieve(self, request: Request, uuid: UUID) -> Response:
        with producttypen_client() as client:
            producttype_response = client.ProductType.retrieve(uuid=uuid)
            content_elementen_response = client.ProductType.list_content(uuid=uuid)

        data = ProductTypeDetailResponse(
            result=msgspec.convert(
                {
                    **msgspec.structs.asdict(producttype_response),
                    "content_elementen": content_elementen_response,
                },
                type=ProductTypeDetail,
                from_attributes=True,
            ),
        )

        return Response(msgspec.to_builtins(data))

    @extend_schema(
        tags=["Producttypen"],
        summary="Create a producttype",
        responses={
            200: ProductTypeList,
            400: OBError,
            404: ExternalServiceError,
            502: ExternalServiceError,
            503: ExternalServiceError,
            504: ExternalServiceError,
        },
    )
    @handle_service_errors
    def create(self, request: Request) -> Response:
        # prepare request body
        try:
            data = msgspec.convert(
                request.data,
                type=ProductTypeCreateRequest,
            )
        except msgspec.ValidationError as exc:
            error_result = OBError(
                code="invalid",
                status=400,
                title="Invalid input.",
                detail="",
                invalid_params=[
                    InvalidParam(
                        name=field_name_of_error(exc),
                        code="invalid",
                        reason=str(exc).split(" - at ")[0],
                    )
                ],
                instance="",
            )
            return Response(data=msgspec.to_builtins(error_result), status=400)

        payload = ProductTypeCreate(
            **msgspec.structs.asdict(data),
            samenvatting="-",
        )

        # request API
        with producttypen_client() as client:
            producttype = client.ProductType.create(payload=payload)

        # transform response
        result = msgspec.convert(
            producttype,
            type=BaseProductType,
            from_attributes=True,
        )

        return Response(msgspec.to_builtins(result), status=status.HTTP_201_CREATED)
