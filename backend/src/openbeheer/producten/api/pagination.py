from maykin_api_clients.contrib.open_product.common import (
    PaginatedResponseBody,
)
from rest_framework.request import Request
from rest_framework.utils.urls import replace_query_param

from openbeheer.types import OBPagination


def build_pagination(
    request: Request,
    data: PaginatedResponseBody,
    *,
    page: int,
    page_size: int,
) -> OBPagination:
    """
    Build pagination object.

    Pagination is performed by Open Product. Open Beheer forwards
    the pagination parameters and rewrites the pagination URLs.
    """
    url = request.build_absolute_uri()

    return OBPagination(
        count=data.count,
        page=page,
        page_size=page_size,
        next=(replace_query_param(url, "page", page + 1) if data.next else None),
        previous=(
            replace_query_param(url, "page", page - 1) if data.previous else None
        ),
    )
