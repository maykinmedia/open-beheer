from django.db import models
from django.utils.translation import gettext_lazy as _

from solo.models import SingletonModel
from zgw_consumers.constants import APITypes


class ProductAPIConfig(SingletonModel):
    producttypen_api_service = models.ForeignKey(
        to="zgw_consumers.Service",
        verbose_name=_("Producttypen API service"),
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text=_("Which service to use to query the Producttypen API."),
        limit_choices_to={"api_type": APITypes.ptc},
        related_name="+",
    )

    class Meta:  # pyright:ignore[reportIncompatibleVariableOverride]
        verbose_name = _("Producten API configuration")

    def __str__(self):
        return "Producten API configuration"
