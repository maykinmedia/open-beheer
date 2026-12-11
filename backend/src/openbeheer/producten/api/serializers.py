from msgspec import UNSET
from msgspec.structs import asdict
from rest_framework import serializers

from openbeheer.types import OBField, OBFieldType


# Query serializer
class PaginationQuerySerializer(serializers.Serializer):
    page = serializers.IntegerField(default=1, min_value=1)


# Response serializers
class FieldOptionSerializer(serializers.Serializer):
    label = serializers.CharField()  # pyright: ignore[reportAssignmentType]
    value = serializers.JSONField()


class FieldMetadataSerializer(serializers.Serializer):
    name = serializers.CharField()
    type = serializers.ChoiceField(choices=list(OBFieldType))
    editable = serializers.BooleanField(default=False)
    required = serializers.BooleanField(required=False)  # pyright: ignore[reportAssignmentType]
    filter_value = serializers.JSONField(required=False)
    filter_lookup = serializers.CharField(required=False)
    options = FieldOptionSerializer(many=True, required=False)

    def to_representation(self, instance: OBField):
        """
        Don't serialize msgspec.UNSET values
        """
        data = {
            key: value for key, value in asdict(instance).items() if value is not UNSET
        }
        return super().to_representation(data)


class PaginationSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    page = serializers.IntegerField()
    page_size = serializers.IntegerField()
    next = serializers.URLField(allow_null=True)
    previous = serializers.URLField(allow_null=True)


class PaginatedListSerializer(serializers.Serializer):
    fields = FieldMetadataSerializer(many=True)  # pyright: ignore[reportAssignmentType]
    pagination = PaginationSerializer()
