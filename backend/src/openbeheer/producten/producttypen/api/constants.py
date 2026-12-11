from typing import get_args

from django.utils.translation import gettext_lazy as _

from maykin_api_clients.contrib.open_product.product_types.product_types import (
    Doelgroep,
)

DOELGROEP_LABELS = {
    "burgers": _("Burgers"),
    "interne_organisatie": _("Interne organisatie"),
    "samenwerkingspartners": _("Samenwerkingspartners"),
    "bedrijven_en_instellingen": _("Bedrijven en instellingen"),
}

DOELGROEP_CHOICES = [
    (value, DOELGROEP_LABELS[value]) for value in get_args(Doelgroep.__value__)
]
