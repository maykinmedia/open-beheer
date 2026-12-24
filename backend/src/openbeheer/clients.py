from contextlib import nullcontext
from functools import wraps
from typing import Callable, Iterable, Iterator, Protocol, runtime_checkable

import msgspec
import structlog
from ape_pie import APIClient
from msgspec.json import decode
from zgw_consumers.client import build_client as _build_client

logger = structlog.get_logger(__name__)


request_lock = nullcontext()
"""e2e tests replace this with a threading.Lock(), to avoid racing vcr.stubs
https://github.com/kevin1024/vcrpy/issues/849"""


def _build_with_logging[**P, C: APIClient](build: Callable[P, C]) -> Callable[P, C]:
    @wraps(build)
    def build_client_with_logging(*args: P.args, **kwargs: P.kwargs) -> C:
        client = build(*args, **kwargs)

        _original_request = client.request

        @wraps(_original_request)
        def logging_request(method: str, url: str | bytes, *args, **kwargs):
            with structlog.contextvars.bound_contextvars(
                base_url=client.base_url,
                client=client.__class__.__name__,
                method=method,
                endpoint=url,
            ):
                with request_lock:
                    response = _original_request(method, url, *args, **kwargs)
                return response

        client.request = logging_request

        return client

    return build_client_with_logging


build_client = _build_with_logging(_build_client)


@runtime_checkable
class PagedResponseProtocol[T](Protocol):
    next: str | None

    # @property is needed because of invariance of protocol attributes
    # i.e. list won't be a correct type here
    # https://mypy.readthedocs.io/en/stable/protocols.html#invariance-of-protocol-attributes
    @property
    def results(self) -> Iterable[T]: ...


def iter_pages[T](
    client: APIClient, response: PagedResponseProtocol[T], response_type=None
) -> Iterator[T]:
    yield from response.results

    # TODO: test and fix iter_pages, maybe we can drop `response_type` param again
    # response.__class__ may decode to dicts, instead of T
    response_type = (
        msgspec.defstruct(
            str(response_type),
            fields=[
                ("next", str | None),
                ("results", list[response_type]),
            ],
        )
        if response_type
        else response.__class__
    )

    assert isinstance(response_type, PagedResponseProtocol)

    while next_url := response.next:
        resp = client.get(next_url)
        resp.raise_for_status()
        response = decode(resp.content, type=response_type, strict=False)
        yield from response.results
