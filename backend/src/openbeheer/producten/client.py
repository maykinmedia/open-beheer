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

logger = structlog.get_logger(__name__)


@cache
def producttypen_client(slug: str = "") -> OpenProductClient | NoReturn:
    """Return the OpenProductClient for the configured ProductTypen service

    The empty slug `""` wil return whatever the "first" is if it exists.
    """
    services = Service.objects.filter(api_type=APITypes.ptc)
    if slug:
        services = services.filter(slug=slug)

    if not (service := services.first()):
        raise ImproperlyConfigured(__("No Producttypen service configured"))

    client = build_client(
        service,
        client_factory=OpenProductClient,
    )
    # passing as arg to build_client doesn't work
    client.headers["Accept-Crs"] = "EPSG:4326"
    return client


@receiver([post_delete, post_save], sender=Service, weak=False)
def _(sender, instance, **_):
    if instance.api_type == APITypes.ptc:
        producttypen_client.cache_clear()
