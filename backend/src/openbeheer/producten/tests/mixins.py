from typing import TYPE_CHECKING

from zgw_consumers.constants import APITypes, AuthTypes
from zgw_consumers.test.factories import ServiceFactory

from openbeheer.producten.config.models import ProductAPIConfig

if TYPE_CHECKING:
    from django.test import TestCase

    BaseTestCase = TestCase
else:
    BaseTestCase = object


class ProductTypeMixin(BaseTestCase):
    """
    create service for the docker-compose Open Product instance.
    """

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()

        service = ServiceFactory.create(
            label="Producttypen API",
            slug="producttypen-service",
            api_root="http://localhost:8005/",
            api_type=APITypes.ptc,
            auth_type=AuthTypes.api_key,
            header_key="Authorization",
            header_value="Token ba9d233e95e04c4a8a661a27daffe7c9bd019067",
        )

        config = ProductAPIConfig.get_solo()
        config.producttypen_api_service = service
        config.save()

    def setUp(self):
        super().setUp()

        self.addCleanup(ProductAPIConfig.clear_cache)
