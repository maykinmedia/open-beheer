from rest_framework import serializers

from ...api.serializers import PaginatedListSerializer, PaginationQuerySerializer
from .constants import DoelGroepChoices


# Query
class ProductTypeQuerySerializer(PaginationQuerySerializer):
    code = serializers.CharField(required=False)
    naam = serializers.CharField(required=False)
    gepubliceerd = serializers.BooleanField(required=False)


# Response
class ThemaSerializer(serializers.Serializer):
    uuid = serializers.UUIDField()
    naam = serializers.CharField()


class ProductTypeSummarySerializer(serializers.Serializer):
    uuid = serializers.UUIDField()
    naam = serializers.CharField()
    doelgroep = serializers.ChoiceField(choices=DoelGroepChoices.choices)
    themas = ThemaSerializer(many=True)
    code = serializers.CharField(max_length=255)
    samenvatting = serializers.CharField()
    aanmaak_datum = serializers.DateTimeField()
    gepubliceerd = serializers.BooleanField()


class ProductTypeListSerializer(PaginatedListSerializer):
    results = ProductTypeSummarySerializer(many=True)
