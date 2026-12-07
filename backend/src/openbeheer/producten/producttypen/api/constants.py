from django.db import models
from django.utils.translation import gettext_lazy as _


class DoelGroepChoices(models.TextChoices):
    burgers = "burgers", _("Burgers")
    interne_organisatie = "interne_organisatie", _("Interne organisatie")
    samenwerkingspartners = "samenwerkingspartners", _("Samenwerkingspartners")
    bedrijven_en_instellingen = (
        "bedrijven_en_instellingen",
        _("Bedrijven en instellingen"),
    )
