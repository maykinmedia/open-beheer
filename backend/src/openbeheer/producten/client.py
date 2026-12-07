from functools import cache
from typing import NoReturn

from django.core.exceptions import ImproperlyConfigured
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver
from django.utils.translation import gettext_lazy as __

import structlog
from maykin_api_clients.contrib.open_product.client import OpenProductClient
from zgw_consumers.constants import APITypes
from zgw_consumers.models import Service

from openbeheer.clients import build_client
from openbeheer.producten.config.models import ProductAPIConfig

logger = structlog.get_logger(__name__)


@cache
def producttypen_client(slug: str = "") -> OpenProductClient | NoReturn:
    """
    Return the OpenProductClient for the configured Producttypen service
    """
    api_config = ProductAPIConfig.get_solo()

    if api_config.producttypen_api_service is None:
        raise ImproperlyConfigured(__("No Producttypen service configured"))

    return build_client(
        api_config.producttypen_api_service, client_factory=OpenProductClient
    )


@receiver([post_delete, post_save], sender=Service, weak=False)
def _(sender, instance, **_):
    if instance.api_type == APITypes.ptc:
        producttypen_client.cache_clear()

    api_config = ProductAPIConfig.get_solo()
    if instance == api_config.producttypen_api_service:
        ProductAPIConfig.clear_cache()


@receiver([post_delete, post_save], sender=ProductAPIConfig, weak=False)
def _(sender, instance, **_):
    producttypen_client.cache_clear()
