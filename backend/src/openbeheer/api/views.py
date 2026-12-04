from __future__ import annotations

from abc import ABC
from collections.abc import Callable
from functools import partial
from typing import (
    TYPE_CHECKING,
    Iterable,
    Mapping,
    NoReturn,
    Protocol,
    Sequence,
    get_origin,
    override,
    runtime_checkable,
)
from uuid import UUID

from django.utils.translation import gettext as _

import structlog
from ape_pie import APIClient
from drf_spectacular.utils import extend_schema
from furl import furl
from msgspec import (
    UNSET,
    Struct,
    ValidationError,
    convert,
    structs,
    to_builtins,
)
from msgspec.json import Encoder, decode
from rest_framework import status
from rest_framework.parsers import BaseParser, JSONParser
from rest_framework.renderers import BaseRenderer, JSONRenderer
from rest_framework.response import Response
from rest_framework.views import APIView as _APIView
from typing_extensions import TypeIs

from openbeheer.api.drf_spectacular.schema import MsgSpecFilterBackend
from openbeheer.clients import iter_pages
from openbeheer.types import (
    CamelCaseFieldName,
    ExternalServiceError,
    OBField,
    OBList,
    OBOption,
    OBPagedQueryParams,
    OBPagination,
)
from openbeheer.utils.decorators import handle_service_errors
from openbeheer.zgw.clients import ztc_client
from openbeheer.zgw.types import (
    DetailResponse,
    FrontendFieldsets,
    VersionSummary,
    ZGWError,
    ZGWResponse,
)
from openbeheer.zgw.types._open_beheer import ob_fields_of_type

if TYPE_CHECKING:
    from rest_framework.request import Request

    from openbeheer.zgw.types._open_beheer import DetailResponseWithoutVersions

    # poor man's Comprarable
    # don't want to import SupportsRichComparison from pyright's private _typeshed
    type Comparable = int | str

logger = structlog.stdlib.get_logger(__name__)

_ENCODER = Encoder()

# requests query param type
type _RequestParamT = (
    str | bytes | int | float | None | Iterable[str | bytes | int | float]
)


class MsgspecJSONRenderer(JSONRenderer):
    def render(self, data, *_, **__) -> bytes:
        match data:
            case None:
                return bytes()
            case bytes():  # response pass-through
                return data
            case _:
                try:
                    return _ENCODER.encode(data)
                except TypeError:  # raised errors contain DRF types
                    return super().render(data, *_, **__)


class _Renderer(Protocol):
    def render(self, data, *args, **kwargs): ...


class MsgspecMixin:
    def render(self: _Renderer, data, *args, **kwargs):
        """Data can be any supported type
        https://jcristharif.com/msgspec/supported-types.html
        this mixin translates it to builtins so any DRF renderer can handle them.
        """
        try:
            return super().render(to_builtins(data), *args, **kwargs)
        except TypeError:
            # data is probably some DRF class returned by exception handling
            return super().render(data, *args, **kwargs)


def _add_mixin(render_class: type[BaseRenderer]) -> type[BaseRenderer]:
    """Return a new `render_class`, with `MsgspecMixin` added

    Adapts any DRF Renderer to support the types of data msgspec supports.
    """
    return type(
        f"Msgspec{render_class.__name__}",
        (MsgspecMixin, render_class),
        {},
    )


class MsgspecAPIView(_APIView):
    serializer_class = None

    @override
    def get_renderers(self) -> list[BaseRenderer]:
        render_classes = (_add_mixin(_class) for _class in self.renderer_classes)
        return [MsgspecJSONRenderer()] + [r() for r in render_classes]

    @override
    def get_parsers(self) -> list[BaseParser]:
        # Because we, pass-through PATCH, POST and PUT data as-is to the service
        # we shouldn't snake_case the incoming json.
        return [JSONParser()] + super().get_parsers()


type Expansion[T: Struct, R] = Callable[[APIClient, Iterable[T]], Iterable[R]]


def fetch_one[T](client: APIClient, path: str, result_type: type[T]) -> T | NoReturn:
    response = client.get(path)
    response.raise_for_status()
    try:
        return decode(response.content, type=result_type)
    except ValidationError:
        logger.info(
            "get_response_decode_failed",
            expected_type=result_type,
            content=response.content,
            service=client.base_url,
            path=path,
        )
        raise


def fetch_response[T](
    client: APIClient,
    path: str,
    params: Mapping,  # XXX: use ztc....Request objects here instead?
    result_type: type[T],
) -> ZGWResponse[T] | NoReturn:
    response = client.get(path, params=params)
    if response.status_code == 404:
        return ZGWResponse(count=1, results=[], next=None, previous=None)
    response.raise_for_status()
    try:
        return decode(response.content, type=ZGWResponse[result_type])
    except ValidationError:
        logger.info(
            "get_response_decode_failed",
            expected_type=ZGWResponse[result_type],
            content=response.content,
            service=client.base_url,
            path=path,
            params=params,
        )
        raise


def fetch_all[T](
    client: APIClient, path: str, params: Mapping, result_type: type[T]
) -> list[T]:
    return list(
        iter_pages(
            client, fetch_response(client, path, params, result_type), result_type
        )
    )


def make_expansion[T: Struct, R](
    path: str, key: Callable[[T], dict], result_type: type[R]
) -> Expansion[T, list[R]]:
    """
    :param path: path or full url that will get passed to APIClient
    :param key: function T -> query param dict that will get passed to APIClient
    :param result_type: type used to decode the .results of the paginated response
                        expand_many will set this result *as is* on the .expand

    Any HTTP/ValidationError will be raised.

    You COULD set result_type to `dict` if you want to just pass-through
    the JSON object from the response
    """

    # TODO: handle returning 1 R?
    def expand(client: APIClient, objects: Iterable[T]) -> Iterable[list[R]]:
        return (fetch_all(client, path, key(obj), result_type) for obj in objects)

    return expand


def expand_many[T: Struct, R](
    client: APIClient,
    expansions: Mapping[str, Expansion[T, R]],  # {attribute_name: expansion}
    objects: Iterable[T],
) -> list[T]:
    "Return new objects with all expansions applied to their ._expand"
    objects = list(objects)
    if not expansions:
        return objects
    szip = partial(zip, strict=True)
    expansion_results = [fetch(client, objects) for fetch in expansions.values()]
    return [
        structs.replace(
            obj,
            _expand=structs.replace(
                obj._expand,  # type: ignore
                **dict(szip(expansions, expansions_for_obj)),
            ),
        )
        for obj, expansions_for_obj in szip(objects, szip(*expansion_results))
    ]


def expand_one[T: Struct, R](
    client: APIClient,
    expansions: Mapping[str, Expansion[T, R]],
    obj: T,
) -> T:
    "Return a new object T with all expansions applied to its ._expand"
    expanded = expand_many(client, expansions, [obj])
    result = expanded[0]

    if len(expanded) > 1:
        logger.error("expansion_limit_exceeded", extra=expanded[1:])

    return result


def create_one[T](
    client: APIClient, path: str, result_type: type[T], data: Mapping
) -> T | ZGWError:
    response = client.post(path, json=data)
    if response.ok:
        try:
            return decode(response.content, type=result_type)
        except ValidationError as e:
            logger.info(
                "post_response_decode_failed",
                error=e,
                expected_type=result_type,
                path=path,
                post_data=data,
            )
            return ZGWError(
                title=_("Invalid OpenZaak response"),
                detail=str(e),
                code="validation_error",
                instance="",
                status=response.status_code,
            )
    else:
        error = decode(response.content, type=ZGWError)
        logger.info(
            "post_failed",
            error=error,
            expected_type=result_type,
            path=path,
            post_data=data,
        )
        return error


def noop(error: ZGWError, index: int) -> ZGWError:
    return error


def create_many[T](
    client: APIClient,
    path: str,
    result_type: type[T],
    data: Iterable[Mapping],
    error_transform: Callable[[ZGWError, int], ZGWError] = noop,
) -> tuple[list[T], list[ZGWError]]:
    results: list[T] = []
    errors: list[ZGWError] = []

    for index, item in enumerate(data):
        match result := create_one(client, path, result_type=result_type, data=item):
            case ZGWError():
                errors.append(error_transform(result, index))
            case _:
                results.append(result)

    return results, errors


def reverse(service_slug: str):
    "Return a UUID -> url reverse function for the ZTC service"
    base_url = ztc_client(service_slug).base_url

    def _as_url(path_param: str, uuid: UUID | object) -> str | None:
        """Reverse a UUID path_param back to a url

        eg. <uuid:zaaktype>
        """
        match path_param, uuid:
            case "eigenschap", UUID():
                return f"{base_url}{path_param}pen/{uuid}"
            case "catalogus", UUID():
                return f"{base_url}{path_param}sen/{uuid}"
            case _, UUID():
                return f"{base_url}{path_param}n/{uuid}"

    return _as_url


class ListView[P: OBPagedQueryParams, T: Struct, S: Struct](MsgspecAPIView):
    return_data_type: type[T]
    """The datatype that the endpoints returns

    This is where you can "whitelist/expose" fields.
    Fields not on the `return_data_type` will be ignored from respones from the Service
    and cannot be returned to the front-end.
    """

    data_type: type[S]
    """The core ZGW datatype"""

    query_type: type[P]
    "Query parameters we accept"

    filter_backends = (MsgSpecFilterBackend,)
    """
    Class attribute used by drf-spectacular to determine which extension to use to
    generate a schema for the query parameters.
    """

    endpoint_path: str
    "Path part of the ZGW API endpoint url"

    expansions: Mapping[str, Expansion[T, object]] = {}
    "Maps T._expand.'attribute_name` to fetch functions"

    def __init__(self, **kwargs):
        # XXX: maybe consider making this an
        # __init_subclass__(cls, list_type: type[T], query_type: type[P], post_type: Struct): ...
        # so all required class vars are always set, and we can do the post method here too

        super().__init__(**kwargs)

        self.get = extend_schema(
            responses={
                "200": OBList[self.return_data_type],
                "400": ZGWError,
                "502": ExternalServiceError,
                "504": ExternalServiceError,
            },
        )(self.get)

    @handle_service_errors
    def get(self, request: Request, slug: str = "", **path_params) -> Response:
        as_url = reverse(slug)
        client = ztc_client(slug=slug)
        params = self.parse_query_params(request, client)

        # insert our path_params that map to ZGW API query_params
        for param, value in path_params.items():
            if hasattr(params, param) and (url := as_url(param, value)):
                setattr(params, param, url)

        data, status_code = self.get_data(client, params)
        match data:
            case ZGWError():
                return Response(data, status=status_code)
            case _:
                return Response(
                    self.paginate(
                        request,
                        data,
                        params.page,
                        fields=self.parse_ob_fields(params),
                    ),
                    status=status_code,
                )

    @handle_service_errors
    def post(self, request: Request, slug: str = "", **path_params) -> Response:
        as_url = reverse(slug)
        with ztc_client(slug) as client:
            data = request.data | {
                param: url
                for param, value in path_params.items()
                if (url := as_url(param, value))
            }
            response = client.post(self.endpoint_path, json=data)

            if not response.ok:
                error = decode(response.content, type=ZGWError)
                return Response(
                    error,
                    status=response.status_code,
                )

            data = decode(
                response.content,
                type=self.data_type,
                strict=False,
            )
            data, errors = self.create_related(client, data, request.data)
            if errors:
                return Response(
                    errors,
                    status.HTTP_400_BAD_REQUEST
                    if all(400 <= e.status < 500 for e in errors)
                    else status.HTTP_500_INTERNAL_SERVER_ERROR,
                )

        return Response(data, status.HTTP_201_CREATED)

    def create_related(
        self, api_client: APIClient, obj: S, request_data: Mapping
    ) -> tuple[S, list[ZGWError]]:
        return obj, []

    def parse_ob_fields(
        self,
        params: P,
        option_overrides: Mapping[CamelCaseFieldName, list[OBOption]] = {},
        *,
        sort_key: Callable[[OBField], Comparable] = lambda f: f.name,
        base_editable: Callable[[CamelCaseFieldName], bool] = bool,
    ) -> list[OBField]:
        """Create OBFields for the attributes on `self.data_type`

        :param params: Incoming query params, so we can echo values back
        :param option_overrides: Normally options are inferred from type annotations
            of `self.return_data_type`, but they may be overridden here.
        :param base_editable: Predicate that takes a field name and returns whether
            that field should be editable. This acts as a baseline condition and is
            logically ANDed with the editability inferred from type annotations and
            other rules.
        """
        return sorted(
            ob_fields_of_type(
                self.return_data_type,
                params,
                option_overrides,
                base_editable=base_editable,
            ),
            key=sort_key,
        )

    def parse_query_params(self, request: Request, api_client: APIClient) -> P:
        "Parse incoming query parameters into a value of `self.query_type`"

        # TODO: Figure out how to deal with intentional lists?
        # request.query_params: ⊑ ImmutableMapping[str, list[str]]
        params_dict: dict[str, str | None] = {
            key: request.query_params.get(key) for key in request.query_params
        }

        params = convert(
            params_dict,
            self.query_type,
            strict=False,  # allow all coercions str -> ...
        )
        return params

    def get_data(
        self,
        api_client: APIClient,
        query_params: P,
        base_params: Mapping[str, _RequestParamT] = {
            "pageSize": 10,
        },
    ) -> tuple[
        ZGWResponse[T] | ZGWError,
        int,
    ]:
        """Perform request to ZGW service and return parsed response data and status_code.

        `query_params`: incoming query params
        `base_params`: "base" query params

        Parameters set in query_params will shadow base_params.
        """

        params: dict[str, _RequestParamT] = {}
        params |= base_params
        params |= to_builtins(query_params)

        expand = params.pop("expand", [])  # no ZTC endpoints have expand
        assert isinstance(expand, Iterable)
        expansions = {a: f for a, f in self.expansions.items() if a in set(expand)}

        with api_client:
            response = api_client.get(self.endpoint_path, params=params)

            if not response.ok:
                error = decode(response.content, type=ZGWError)
                return error, response.status_code

            content = response.content

            try:
                data = decode(
                    content,
                    type=ZGWResponse[self.return_data_type],
                    strict=False,
                )
                data.results = expand_many(api_client, expansions, data.results)

                return data, response.status_code
            except ValidationError as e:
                logger.debug("invalid_service", validation_error=e)
                return ZGWError(
                    code="Bad response",
                    title="Server returned out of spec response",
                    detail=str(e),
                    instance="",
                    status=500,
                    invalid_params=[],
                ), 500

    @staticmethod
    def paginate(
        request: Request,
        data: ZGWResponse[T],
        page: int,
        fields: Sequence[OBField] = [],
        page_size: int = 10,
    ) -> OBList[T]:
        """Paginate ZGW response data.

        We don't use DRF Pagination classes, because we "just" relay paginated
        ZGW Service responses. This function, takes care of the required URI translations.
        """

        # transform the Service URL to our own
        self_url = furl(request.build_absolute_uri())
        next_url = self_url.copy()
        next_url.args.set("page", page + 1)
        prev_url = self_url.copy()
        prev_url.args.set("page", page - 1)

        return OBList(
            fields=fields,
            pagination=OBPagination(
                count=data.count,
                page=page,
                next=data.next and str(next_url),
                previous=data.previous and str(prev_url),
                page_size=page_size,
            ),
            results=data.results,
        )


@runtime_checkable
class DetailWithVersions[T: Struct](Protocol):
    has_versions: bool = True

    def get_item_versions(
        self, slug: str, data: T
    ) -> tuple[list[T] | ZGWError, int]: ...

    def format_version(self, data: T) -> VersionSummary: ...


@runtime_checkable
class DetailViewWithoutVersions(Protocol):
    has_versions: bool = False


class DetailView[T: Struct](MsgspecAPIView, ABC):
    data_type: type[T]
    return_data_type: (
        type[T] | type[DetailResponse[T]] | type[DetailResponseWithoutVersions[T]]
    )
    """The datatype that the endpoints returns"""

    has_versions: bool
    endpoint_path: str
    expansions: Mapping[str, Expansion[T, object]] = {}

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        set_schema_responses = extend_schema(
            responses={
                "200": self.return_data_type,
                "400": ZGWError,
                "502": ExternalServiceError,
                "504": ExternalServiceError,
            }
        )
        self.get = set_schema_responses(self.get)
        self.put = set_schema_responses(self.put)
        self.patch = set_schema_responses(self.patch)
        self.delete = extend_schema(
            responses={
                "204": None,
                "400": ZGWError,
                "502": ExternalServiceError,
                "504": ExternalServiceError,
            },
        )(self.delete)

    def get_item_data(self, slug: str, uuid: UUID) -> tuple[T | ZGWError, int]:
        with ztc_client(slug) as client:
            response = client.get(
                self.endpoint_path.format(uuid=uuid),
            )

            if not response.ok:
                # error = decode(response.content, type=ValidatieFout) # TODO: the OZ 404 response gives invalid JSON back
                return ZGWError(
                    code="",
                    title="",
                    detail="",
                    instance="",
                    status=response.status_code,
                    invalid_params=[],
                ), response.status_code

            content = response.content
            try:
                return self._expand(
                    client,
                    decode(
                        content,
                        type=self.data_type,
                        strict=False,
                    ),
                ), response.status_code
            except ValidationError as e:
                return ZGWError(
                    code="Bad response",
                    title="Server returned out of spec response",
                    detail=str(e),
                    instance="",
                    status=500,
                    invalid_params=[],
                ), 500

    def _expand(self, client, object: T):
        return expand_one(client, self.expansions, object)

    def get_fields(
        self,
        data: T,
        option_overrides: Mapping[str, list[OBOption]] = {},
        *,
        base_editable: Callable[[str], bool] = bool,
    ) -> Iterable[OBField]:
        """Create OBFields for attributes on `data`.

        :param option_overrides: Normally options are inferred from type annotations
            of `self.return_data_type`, but they may be overridden here.
        :param base_editable: Predicate that takes a field name and returns whether
            that field should be editable. This acts as a baseline condition and is
            logically ANDed with the editability inferred from type annotations and
            other rules.
        """
        return ob_fields_of_type(
            self.data_type,
            option_overrides=option_overrides,
            base_editable=base_editable,
        )

    def _has_return_type(self, obj: object) -> TypeIs[T | ZGWError]:
        # obj has correct return_data_type, so we can return it
        # see pyright #10916 why this is pulled into a type guard
        return isinstance(
            obj, (ZGWError, get_origin(self.return_data_type) or self.return_data_type)
        )

    @handle_service_errors
    def get(self, request: Request, slug: str, uuid: UUID, *args, **kwargs) -> Response:
        data, status_code = self.get_item_data(slug, uuid)

        if self._has_return_type(data):
            return Response(data, status=status_code)

        versions = []
        if self.has_versions:
            assert isinstance(self, DetailWithVersions)
            versions, status_code = self.get_item_versions(slug, data)

            if isinstance(versions, ZGWError):
                return Response(versions, status=status_code)

            versions = [self.format_version(version) for version in versions]

        response_data = DetailResponse(
            versions=(versions if self.has_versions else UNSET),
            result=data,
            fieldsets=self.get_fieldsets(),
            fields=list(self.get_fields(data)),
        )

        return Response(response_data)

    def update(
        self, request: Request, slug: str, uuid: UUID, is_partial: bool = True
    ) -> Response:
        with ztc_client(slug) as client:
            handler = client.patch if is_partial else client.put
            response = handler(self.endpoint_path.format(uuid=uuid), json=request.data)

            if not response.ok:
                error = decode(response.content, type=ZGWError)
                return Response(
                    error,
                    status=response.status_code,
                )

            data = self._expand(
                client,
                decode(
                    response.content,
                    type=self.data_type,
                    strict=False,
                ),
            )

        if isinstance(
            data, (ZGWError, get_origin(self.return_data_type) or self.return_data_type)
        ):
            return Response(data, status=response.status_code)

        versions = []
        if self.has_versions:
            assert isinstance(self, DetailWithVersions)
            versions, status_code = self.get_item_versions(slug, data)

            if isinstance(versions, ZGWError):
                return Response(versions, status=status_code)

            versions = [self.format_version(version) for version in versions]

        response_data = DetailResponse(
            versions=versions if self.has_versions else UNSET,
            result=data,
            fieldsets=self.get_fieldsets(),
            fields=list(self.get_fields(data)),
        )

        return Response(response_data)

    @handle_service_errors
    def patch(
        self, request: Request, slug: str, uuid: UUID, *args, **path_params
    ) -> Response:
        as_url = reverse(slug)
        request.data.update(
            {
                param: url
                for param, v in path_params.items()
                if (url := as_url(param, v))
            }
        )
        return self.update(request, slug, uuid, is_partial=True)

    @handle_service_errors
    def put(
        self, request: Request, slug: str, uuid: UUID, *args, **path_params
    ) -> Response:
        as_url = reverse(slug)
        request.data.update(
            {
                param: url
                for param, v in path_params.items()
                if (url := as_url(param, v))
            }
        )
        return self.update(request, slug, uuid, is_partial=False)

    @handle_service_errors
    def delete(
        self, request: Request, slug: str, uuid: UUID, *args, **kwargs
    ) -> Response:
        with ztc_client(slug) as client:
            response = client.delete(self.endpoint_path.format(uuid=uuid))

            if not response.ok:
                error = decode(response.content, type=ZGWError)
                return Response(
                    error,
                    status=response.status_code,
                )

            return Response(status=status.HTTP_204_NO_CONTENT)

    def get_fieldsets(self) -> FrontendFieldsets:
        return []
