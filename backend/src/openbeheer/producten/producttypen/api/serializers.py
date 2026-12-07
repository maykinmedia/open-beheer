from rest_framework import serializers

from .constants import DoelGroepChoices


class ThemaSerializer(serializers.Serializer):
    uuid = serializers.UUIDField()
    naam = serializers.CharField()


class ProductTypeSummarySerializer(serializers.Serializer):
    uuid = serializers.UUIDField()
    doelgroep = serializers.ChoiceField(choices=DoelGroepChoices.choices)
    themas = ThemaSerializer(many=True)
    code = serializers.CharField(max_length=255)
    samenvatting = serializers.CharField()
    aanmaak_datum = serializers.DateTimeField()
    gepubliceerd = serializers.BooleanField()
