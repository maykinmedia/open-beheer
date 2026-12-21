from uuid import UUID

import requests_mock
from rest_framework import status
from rest_framework.reverse import reverse

from openbeheer.accounts.tests.factories import UserFactory
from openbeheer.producten.tests.mixins import ProductTypeMixin
from openbeheer.utils.tests import VCRAPITestCase

PRODUCTTYPE_UUID = UUID("68faeb6a-8745-4eeb-b387-c9daabbeeb17")
ANOTHER_UUID = UUID("0573ffed-11f3-4d6d-9e99-fb39f8edaaae")


class ProductTypeDetailViewTests(ProductTypeMixin, VCRAPITestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.user = UserFactory.create()

    def setUp(self):
        super().setUp()

        self.url = reverse(
            "api:producten:producttypen:producttype-detail",
            kwargs={"uuid": PRODUCTTYPE_UUID},
        )
        self.op_url = (
            f"http://localhost:8005/producttypen/api/v1/producttypen/{PRODUCTTYPE_UUID}"
        )

    def test_not_authenticated(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        if self.cassette:
            self.assertEqual(len(self.cassette.requests), 0)

    def test_retrieve_producttype(self):
        self.client.force_login(self.user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertEqual(
            response.json(),
            {
                "result": {
                    "uuid": str(PRODUCTTYPE_UUID),
                    "naam": "Parkeervergunning",
                    "doelgroep": "samenwerkingspartners",
                    "themas": [
                        {
                            "uuid": "5542dbd7-a696-4ab2-8111-7c8f2d140fba",
                            "naam": "Parkeren",
                        }
                    ],
                    "code": "PARKVER",
                    "samenvatting": (
                        "Woont u in een buurt met betaald parkeren\\? "
                        "Dan kunt u een parkeervergunning bewoner aanvragen\\. "
                        "Als u aan de voorwaarden voldoet\\, dan krijgt u de "
                        "parkeervergunning meteen\\. Tenzij er een wachtlijst "
                        "is in uw buurt\\. Of als de auto niet op uw naam staat\\."
                    ),
                    "aanmaakDatum": "2026-09-02T16:25:03.501000+02:00",
                    "gepubliceerd": True,
                    "interneOpmerkingen": "",
                    "contentElementen": [
                        {
                            "uuid": "258b1a6a-5caf-4905-a75b-54a2f205251b",
                            "content": "Woont u in een gebied waar betaald parkeren geldt\\? Dan kunt u mogelijk een bewonersparkeervergunning aanvragen\\. Met deze vergunning kunt u parkeren binnen het parkeergebied waarvoor uw vergunning geldig is\\.",
                            "aanvullendeInformatie": "Voor leaseauto\\'s en bedrijfsauto\\'s kunnen aanvullende bewijsstukken nodig zijn\\.",
                            "labels": ["Beschrijving"],
                        },
                        {
                            "uuid": "082c34ea-6212-4540-aa77-19d3fc320dfd",
                            "content": "Hebt u vragen over uw parkeervergunning\\? Neem contact op met de gemeente of maak een afspraak bij de gemeentelijke balie\\.",
                            "aanvullendeInformatie": "",
                            "labels": ["Contact"],
                        },
                    ],
                }
            },
        )

        if self.cassette:
            self.assertEqual(len(self.cassette.requests), 2)
            request_1, request_2 = self.cassette.requests
            self.assertEqual(request_1.method, "GET")
            self.assertEqual(request_1.uri, self.op_url)

            self.assertEqual(request_2.method, "GET")
            self.assertEqual(request_2.uri, f"{self.op_url}/content")

    def test_producttype_not_found(self):
        self.client.force_login(self.user)

        url = reverse(
            "api:producten:producttypen:producttype-detail",
            kwargs={"uuid": ANOTHER_UUID},
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(
            response.json(),
            {
                "title": "Not found",
                "detail": "The requested resource was not found.",
                "code": "not_found",
                "status": 404,
            },
        )

    def test_upstream_server_error(self):
        self.client.force_login(self.user)

        with requests_mock.Mocker() as mock:
            mock.get(self.op_url, status_code=500)

            response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_502_BAD_GATEWAY,
        )
        self.assertEqual(
            response.json(),
            {
                "title": "External service error",
                "detail": "The external service returned an invalid response.",
                "code": "external_service_error",
                "status": 502,
            },
        )
