from functools import wraps
from typing import Callable, ParamSpec

from django.core.exceptions import ImproperlyConfigured

import msgspec
from djangorestframework_camel_case.util import camelize
from maykin_api_clients.core import (
    ClientDecodeError,
    ClientHTTPResponseError,
    ClientIOError,
    ClientTimeoutError,
)
from msgspec import to_builtins
from requests.exceptions import ConnectionError, Timeout
from rest_framework.response import Response

from openbeheer.types import ExternalServiceError, OBError

Params = ParamSpec("Params")


def handle_service_errors(
    func: Callable[Params, Response],
) -> Callable[Params, Response]:
    """Try/except calls to external services

    Decorator to avoid crashes in case the external services (like Open Zaak or the Selectielijst API)
    are down. To be used with Views functions that request data from external services as follows:

    .. code:: python

        @handle_service_errors
        def get(request, *args, **kwargs) -> Response:
            ...
    """

    @wraps(func)
    def wrapper(*args: Params.args, **kwargs: Params.kwargs) -> Response:
        try:
            response = func(*args, **kwargs)
        except (ClientTimeoutError, Timeout):
            data = ExternalServiceError(
                title="Timeout error",
                detail="The request to the external service timed out.",
                code="timeout_error",
                status=504,
            )
            return Response(to_builtins(data), status=504)
        except (ClientIOError, ConnectionError):
            data = ExternalServiceError(
                title="Connection error",
                detail="Could not connect to external service.",
                code="connection_error",
                status=502,
            )
            return Response(to_builtins(data), status=502)
        except ImproperlyConfigured as e:
            data = ExternalServiceError(
                title="Configuration error",
                detail=str(e),
                code="configuration_error",
                status=503,  # Service Unavailable
            )
            return Response(to_builtins(data), status=503)

        except ClientHTTPResponseError as e:
            data = OBError(
                title="HTTP response error",
                detail=e.detail,
                code="http_response_error",
                status=e.status_code,
                instance="",
            )
            # special response type for validation error
            if e.status_code == 400:
                try:
                    validation_data = msgspec.convert(
                        camelize(msgspec.json.decode(e.response.content)),
                        type=OBError,
                    )
                    validation_data.status = e.status_code
                except msgspec.DecodeError:
                    ...
                else:
                    data = validation_data

                return Response(to_builtins(data), status=e.status_code)
            data = ExternalServiceError(
                title="HTTP response error",
                detail=e.detail,
                code="http_response_error",
                status=e.status_code,
            )
            return Response(to_builtins(data), status=e.status_code)

        except ClientDecodeError:
            data = ExternalServiceError(
                title="External service error",
                detail="The external service returned an invalid response.",
                code="external_service_error",
                status=502,
            )
            return Response(to_builtins(data), status=502)

        return response

    return wrapper
