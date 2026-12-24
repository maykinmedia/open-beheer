import requests_mock
from rest_framework import status
from rest_framework.reverse import reverse

from openbeheer.accounts.tests.factories import UserFactory
from openbeheer.producten.tests.mixins import ProductTypeMixin
from openbeheer.utils.tests import VCRAPITestCase


class ThemaViewTests(ProductTypeMixin, VCRAPITestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.user = UserFactory.create()

    def setUp(self):
        super().setUp()
        self.url = reverse("api:producten:themas:choices")

    def test_not_authenticated(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        if self.cassette:
            self.assertEqual(len(self.cassette.requests), 0)

    def test_thema_choices(self):
        self.client.force_login(self.user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.json(),
            [{"label": "Parkeren", "value": "5542dbd7-a696-4ab2-8111-7c8f2d140fba"}],
        )

        if self.cassette:
            self.assertEqual(len(self.cassette.requests), 1)

    def test_upstream_server_error(self):
        self.client.force_login(self.user)

        with requests_mock.Mocker() as mock:
            mock.get(
                "http://localhost:8005/producttypen/api/v1/themas",
                status_code=500,
            )
            response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_502_BAD_GATEWAY)
        self.assertEqual(
            response.json(),
            {
                "title": "External service error",
                "detail": "The external service returned an invalid response.",
                "code": "external_service_error",
                "status": 502,
            },
        )
