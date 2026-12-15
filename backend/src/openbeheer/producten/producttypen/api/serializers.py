from django.utils.translation import gettext_lazy as _

from rest_framework import serializers

from ...api.serializers import (
    FieldMetadataSerializer,
    PaginatedListSerializer,
    PaginationQuerySerializer,
)
from .constants import DOELGROEP_CHOICES
from .metadata import PRODUCTTYPE_LIST_FIELDS


# Query
class ProductTypeQuerySerializer(PaginationQuerySerializer):
    code = serializers.CharField(required=False)
    naam = serializers.CharField(required=False)
    naam__icontains = serializers.CharField(required=False)
    gepubliceerd = serializers.BooleanField(required=False)


# Response
class ProductTypeFieldMetadataSerializer(FieldMetadataSerializer):
    name = serializers.ChoiceField(
        label=_("Field name"),
        help_text=_("The name of the corresponding producttype field."),
        choices=[field.name for field in PRODUCTTYPE_LIST_FIELDS],
    )


class ThemaSerializer(serializers.Serializer):
    uuid = serializers.UUIDField()
    naam = serializers.CharField()


class ProductTypeDetailSerializer(serializers.Serializer):
    uuid = serializers.UUIDField()
    naam = serializers.CharField()
    doelgroep = serializers.ChoiceField(choices=DOELGROEP_CHOICES)
    themas = ThemaSerializer(many=True)
    code = serializers.CharField(max_length=255)
    samenvatting = serializers.CharField()
    aanmaak_datum = serializers.DateTimeField()
    gepubliceerd = serializers.BooleanField()


class ProductTypeListSerializer(PaginatedListSerializer):
    fields = ProductTypeFieldMetadataSerializer(
        label=_("Fields"),
        help_text=_("Metadata describing the producttype fields."),
        many=True,
    )
    results = ProductTypeDetailSerializer(many=True)
