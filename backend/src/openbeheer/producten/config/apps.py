from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class ProductenConfigAppConfig(AppConfig):
    name = "openbeheer.producten.config"
    label = "producten_config"
    verbose_name = _("Producten configuration")
