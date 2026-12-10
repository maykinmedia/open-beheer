from rest_framework import serializers

from openbeheer.types import OBFieldType


class FieldOptionSerializer(serializers.Serializer):
    label = serializers.CharField()
    value = serializers.JSONField()


class FieldMetadataSerializer(serializers.Serializer):
    naam = serializers.CharField()
    type = serializers.ChoiceField(choices=list(OBFieldType))
    editable = serializers.BooleanField(default=False)

    required = serializers.BooleanField(required=False)
    filter_value = serializers.JSONField(required=False)
    filter_lookup = serializers.CharField(required=False)
    options = FieldOptionSerializer(many=True, required=False)


class PaginationSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    page = serializers.IntegerField()
    page_size = serializers.IntegerField()
    next = serializers.URLField(allow_null=True)
    previous = serializers.URLField(allow_null=True)


class PaginatedListSerializer(serializers.Serializer):
    fields = FieldMetadataSerializer(many=True)
    pagination = PaginationSerializer()