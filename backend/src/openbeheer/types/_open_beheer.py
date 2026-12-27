"""Shared data types used in requests and responses of BFF"""

import enum
from typing import (
    Annotated,
    Literal,
    Self,
    Sequence,
    TypeAlias,
    TypeAliasType,
    get_args,
    get_origin,
)

import msgspec
from msgspec import UNSET, Meta, Struct, UnsetType

from openbeheer.utils import camelize

CamelCaseFieldName: TypeAlias = str
"e.g.: _expand.roltype.omschrijvingGeneriek"


class OBPagedQueryParams(Struct):
    "Base class for query parameters of paginated views"

    # they need a page
    page: int = 1


class OBPagination(Struct, rename="camel"):
    count: int
    page: int
    page_size: int
    next: str | None
    previous: str | None


class OBOption[T](Struct, frozen=True):
    "The label, value pair for when a `T` has to be presented in some selection"

    label: str
    value: T

    @classmethod
    def from_enum(cls, enum: enum.EnumType) -> list[Self]:
        """Note this is from an enum_type, not an enum value.
        So SomeEnum, not SomeEnum.member.
        """
        # XXX: maybe we can use the enums from vng_common? Those have nice labels
        return [
            cls(label=str(e.value), value=e.value) for e in enum._member_map_.values()
        ]

    @classmethod
    def from_literal(cls, annotation) -> list[Self]:
        """Create options from a Literal type or type alias."""
        if isinstance(annotation, TypeAliasType):
            annotation = annotation.__value__

        if get_origin(annotation) is not Literal:
            raise TypeError("Expected a Literal type.")

        return [cls(label=str(value), value=value) for value in get_args(annotation)]


class OBFieldType(enum.StrEnum):
    "Used by frontend to decide widget etc."

    boolean = enum.auto()
    date = enum.auto()
    # daterange = enum.auto()
    duration = enum.auto()
    """ISO 8601 duration:
    PnYnMnDTnHnMnS
    PnW
    P<date>T<time>
    """
    # null = enum.auto()
    number = enum.auto()
    string = enum.auto()
    text = enum.auto()
    # jsx = enum.auto()


class OBField[T](Struct, rename="camel", omit_defaults=True):
    """Used by frontend to draw list views"""

    name: str
    "the attribute of `T` this instance describes"

    type: OBFieldType

    filter_value: T | UnsetType = msgspec.UNSET
    'The currently "selected" value'

    filter_lookup: str | UnsetType = msgspec.UNSET
    """The "lookup" (query parameter) to use for this field while filtering (e.g.
    "omschrijving__icontains")."""

    options: list[OBOption] | UnsetType = msgspec.UNSET
    "fields that are not query parameter MAY need options too"

    editable: bool = False
    "fields may be included/excluded from editing"

    required: bool | UnsetType = msgspec.UNSET
    """May this field be null or undefined?
    NB: this is not the same as OAS/jsonschema required!"""
    # Should we take into account whether we know a default value?

    def __post_init__(self):
        # camelize value of name
        self.name = camelize(self.name)


class OBList[T](Struct):
    """Used to draw list views on the frontend."""

    fields: Sequence[OBField]
    "Each field will become a column"

    pagination: OBPagination
    "Used for pagination widget"

    results: Sequence[T]
    'The "rows" in the list. All `fields` MUST be an attribute on each `T`'


class DetailResponse[T](Struct):
    result: T


# errors
class ExternalServiceError(Struct):
    code: str
    title: str
    detail: str
    status: int


class InvalidParam(Struct):
    name: Annotated[str, Meta(description="Naam van het veld met ongeldige gegevens")]
    code: Annotated[str, Meta(description="Systeemcode die het type fout aangeeft")]
    reason: Annotated[
        str, Meta(description="Uitleg wat er precies fout is met de gegevens")
    ]


class OBError(Struct, rename="camel"):
    code: Annotated[str, Meta(description="Systeemcode die het type fout aangeeft")]
    title: Annotated[str, Meta(description="Generieke titel voor het type fout")]
    status: Annotated[int, Meta(description="De HTTP status code")]
    detail: Annotated[
        str, Meta(description="Extra informatie bij de fout, indien beschikbaar")
    ]
    instance: Annotated[
        str,
        Meta(
            description="URI met referentie naar dit specifiek voorkomen van de fout. Deze kan gebruikt worden in combinatie met server logs, bijvoorbeeld."
        ),
    ]
    invalid_params: list[InvalidParam] | UnsetType = UNSET
    type: (
        Annotated[
            str,
            Meta(
                description="URI referentie naar het type fout, bedoeld voor developers"
            ),
        ]
        | None
    ) = None
