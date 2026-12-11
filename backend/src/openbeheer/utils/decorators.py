from functools import wraps
from typing import Callable, ParamSpec

from django.core.exceptions import ImproperlyConfigured

from maykin_api_clients.core.exceptions import (
    ClientResourceNotFoundError,
    ClientResponseError,
)
from msgspec import to_builtins
from requests.exceptions import ConnectionError, ReadTimeout
from rest_framework.response import Response

from openbeheer.types import ExternalServiceError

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
        except ConnectionError:
            data = ExternalServiceError(
                title="Connection error",
                detail="Could not connect to external service.",
                code="connection_error",
                status=502,
            )
            return Response(to_builtins(data), status=502)
        except ReadTimeout:
            data = ExternalServiceError(
                title="Timeout error",
                detail="The request to the external service timed out.",
                code="timeout_error",
                status=504,
            )
            return Response(to_builtins(data), status=504)
        except ImproperlyConfigured as e:
            data = ExternalServiceError(
                title="Configuration error",
                detail=str(e),
                code="configuration_error",
                status=503,  # Service Unavailable
            )
            return Response(to_builtins(data), status=503)

        # maykin-api-clients errors
        except ClientResourceNotFoundError:
            data = ExternalServiceError(
                title="Not found",
                detail="The requested resource was not found.",
                code="not_found",
                status=404,
            )
            return Response(to_builtins(data), status=404)
        except ClientResponseError:
            data = ExternalServiceError(
                title="External service error",
                detail="The external service returned an invalid response.",
                code="external_service_error",
                status=502,
            )
            return Response(to_builtins(data), status=502)

        return response

    return wrapper
