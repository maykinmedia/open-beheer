from typing import TypeAlias

from django.utils.translation import gettext_lazy as _

from drf_spectacular.utils import extend_schema_field, extend_schema_serializer
from msgspec import UNSET
from msgspec.structs import asdict
from rest_framework import serializers

from openbeheer.types import OBField, OBFieldType

Scalar: TypeAlias = str | int | float | bool


@extend_schema_field(
    {
        "oneOf": [
            {"type": "string"},
            {"type": "number"},
            {"type": "boolean"},
        ]
    }
)
class ScalarField(serializers.JSONField):
    """A JSON field that accepts only scalar values."""

    default_error_messages = {
        "invalid_type": _("Expected a string, number or boolean."),
    }

    def to_internal_value(self, data):
        value = super().to_internal_value(data)

        if not isinstance(value, Scalar):
            self.fail("invalid_type")

        return value


# Query serializer
class PaginationQuerySerializer(serializers.Serializer):
    page = serializers.IntegerField(
        label=_("Page"),
        help_text=_("The page number to retrieve, starting at 1."),
        default=1,
        min_value=1,
    )


# Response serializers
class FieldOptionSerializer(serializers.Serializer):
    label = serializers.CharField(  # pyright: ignore[reportAssignmentType]
        label=_("Label"),
        help_text=_("The human-readable label of the option."),
    )
    value = ScalarField(
        label=_("Value"),
        help_text=_("The underlying value of the option."),
    )


class FieldMetadataSerializer(serializers.Serializer):
    name = serializers.CharField(
        label=_("Field name"),
        help_text=_("The name of the field."),
    )
    type = serializers.ChoiceField(
        label=_("Field type"),
        help_text=_("The type used by the frontend to display the field."),
        choices=list(OBFieldType),
    )
    editable = serializers.BooleanField(
        label=_("Editable"),
        help_text=_("Indicates whether the field can be edited."),
        default=False,
    )
    required = serializers.BooleanField(  # pyright: ignore[reportAssignmentType]
        label=_("Required"),
        help_text=_("Indicates whether a value is required."),
        required=False,
    )
    filter_value = ScalarField(
        label=_("Filter value"),
        help_text=_("The currently applied filter value."),
        required=False,
    )
    filter_lookup = serializers.CharField(
        label=_("Filter lookup"),
        help_text=_("The query parameter used to filter results by this field."),
        required=False,
    )
    options = FieldOptionSerializer(
        label=_("Options"),
        help_text=_("The available options for this field, if applicable."),
        many=True,
        required=False,
    )

    def to_representation(self, instance: OBField):
        """
        Don't serialize msgspec.UNSET values
        """
        data = {
            key: value for key, value in asdict(instance).items() if value is not UNSET
        }
        return super().to_representation(data)


class PaginationSerializer(serializers.Serializer):
    count = serializers.IntegerField(
        label=_("Total count"),
        help_text=_("The total number of results matching the applied filters."),
    )
    page = serializers.IntegerField(
        label=_("Current page"),
        help_text=_("The page number of the current results."),
    )
    page_size = serializers.IntegerField(
        label=_("Page size"),
        help_text=_("The maximum number of results returned per page."),
    )
    next = serializers.URLField(
        label=_("Next page"),
        help_text=_("The URL of the next page of results, or null if there is none."),
        allow_null=True,
    )
    previous = serializers.URLField(
        label=_("Previous page"),
        help_text=_(
            "The URL of the previous page of results, or null if there is none."
        ),
        allow_null=True,
    )


@extend_schema_serializer(many=False)
class PaginatedListSerializer(serializers.Serializer):
    fields = FieldMetadataSerializer(  # pyright: ignore[reportAssignmentType]
        label=_("Fields"),
        help_text=_(
            "Metadata describing the available columns, "
            "filter lookups and display options."
        ),
        many=True,
    )
    pagination = PaginationSerializer(
        label=_("Pagination"),
        help_text=_("Pagination information for the returned results."),
    )
