from msgspec import Struct

from openbeheer.types import OBError


class ZGWError(OBError): ...


class ZGWResponse[T](Struct):
    count: int
    next: str | None  # URL
    previous: str | None  # URL
    results: list[T]
