import requests_mock
from requests.exceptions import ConnectionError
from rest_framework import status
from rest_framework.reverse import reverse

from openbeheer.accounts.tests.factories import UserFactory
from openbeheer.producten.tests.mixins import ProductTypeMixin
from openbeheer.utils.tests import VCRAPITestCase


class ProductTypeListViewTests(ProductTypeMixin, VCRAPITestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.user = UserFactory.create()

    def setUp(self):
        super().setUp()
        self.url = reverse("api:producten:producttypen:producttype-list")

    def test_not_authenticated(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        if self.cassette:
            self.assertEqual(len(self.cassette.requests), 0)

    def test_list_producttypen(self):
        self.client.force_login(self.user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = response.json()

        expected_medatada = [
            {"name": "uuid", "type": "string", "editable": False},
            {
                "name": "code",
                "type": "string",
                "editable": False,
                "filterLookup": "code",
            },
            {
                "name": "naam",
                "type": "string",
                "editable": False,
                "filterLookup": "naam",
            },
            {
                "name": "doelgroep",
                "type": "string",
                "editable": False,
                "options": [
                    {"label": "Burgers", "value": "burgers"},
                    {"label": "Interne organisatie", "value": "interne_organisatie"},
                    {
                        "label": "Samenwerkingspartners",
                        "value": "samenwerkingspartners",
                    },
                    {
                        "label": "Bedrijven en instellingen",
                        "value": "bedrijven_en_instellingen",
                    },
                ],
            },
            {"name": "themas", "type": "string", "editable": False},
            {"name": "samenvatting", "type": "text", "editable": False},
            {"name": "aanmaakDatum", "type": "date", "editable": False},
            {
                "name": "gepubliceerd",
                "type": "boolean",
                "editable": False,
                "filterLookup": "gepubliceerd",
            },
        ]
        # from docker compose fixtures
        expected_results = [
            {
                "uuid": "68faeb6a-8745-4eeb-b387-c9daabbeeb17",
                "naam": "Parkeervergunning",
                "doelgroep": "samenwerkingspartners",
                "themas": [
                    {
                        "uuid": "5542dbd7-a696-4ab2-8111-7c8f2d140fba",
                        "naam": "Parkeren",
                    }
                ],
                "code": "PARKVER",
                "samenvatting": "Woont u in een buurt met betaald parkeren\\? Dan kunt u een parkeervergunning bewoner aanvragen\\. Als u aan de voorwaarden voldoet\\, dan krijgt u de parkeervergunning meteen\\. Tenzij er een wachtlijst is in uw buurt\\. Of als de auto niet op uw naam staat\\.",
                "aanmaakDatum": "2026-09-02T16:25:03.501000+02:00",
                "gepubliceerd": True,
            }
        ]

        self.assertEqual(set(data), {"fields", "pagination", "results"})
        self.assertEqual(
            data["pagination"],
            {
                "count": 1,
                "page": 1,
                "pageSize": 10,
                "next": None,
                "previous": None,
            },
        )
        self.assertEqual(data["fields"], expected_medatada)
        self.assertEqual(data["results"], expected_results)

        if self.cassette:
            self.assertEqual(len(self.cassette.requests), 1)
            self.assertEqual(
                dict(self.cassette.requests[0].query),
                {"page": "1", "page_size": "10"},
            )

    def test_filter_by_code(self):
        self.client.force_login(self.user)

        response = self.client.get(self.url, {"code": "PARKVER"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = response.json()

        self.assertEqual(data["pagination"]["count"], 1)
        self.assertEqual(len(data["results"]), 1)
        self.assertEqual(data["results"][0]["code"], "PARKVER")

        fields = {field["name"]: field for field in data["fields"]}

        self.assertEqual(fields["code"]["filterValue"], "PARKVER")

        if self.cassette:
            self.assertEqual(
                dict(self.cassette.requests[0].query),
                {"page": "1", "page_size": "10", "code": "PARKVER"},
            )

    def test_filter_by_naam(self):
        self.client.force_login(self.user)

        response = self.client.get(self.url, {"naam": "Parkeervergunning"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = response.json()

        self.assertEqual(data["pagination"]["count"], 1)
        self.assertEqual(data["results"][0]["naam"], "Parkeervergunning")

        fields = {field["name"]: field for field in data["fields"]}

        self.assertEqual(fields["naam"]["filterValue"], "Parkeervergunning")

        if self.cassette:
            self.assertEqual(
                dict(self.cassette.requests[0].query),
                {"page": "1", "page_size": "10", "naam": "Parkeervergunning"},
            )

    def test_filter_by_gepubliceerd(self):
        self.client.force_login(self.user)

        response = self.client.get(self.url, {"gepubliceerd": True})

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = response.json()

        self.assertEqual(data["pagination"]["count"], 1)
        self.assertTrue(data["results"][0]["gepubliceerd"])

        fields = {field["name"]: field for field in data["fields"]}

        self.assertTrue(fields["gepubliceerd"]["filterValue"])

        if self.cassette:
            self.assertEqual(
                dict(self.cassette.requests[0].query),
                {"page": "1", "page_size": "10", "gepubliceerd": "True"},
            )

    def test_no_matching_producttypen(self):
        self.client.force_login(self.user)

        response = self.client.get(self.url, {"code": "NONEXISTENT"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = response.json()

        self.assertEqual(data["results"], [])
        self.assertEqual(
            data["pagination"],
            {
                "count": 0,
                "page": 1,
                "pageSize": 10,
                "next": None,
                "previous": None,
            },
        )

    def test_invalid_query_param(self):
        self.client.force_login(self.user)

        response = self.client.get(self.url, {"gepubliceerd": "some"})

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        if self.cassette:
            self.assertEqual(len(self.cassette.requests), 0)

    def test_upstream_invalid_page(self):
        self.client.force_login(self.user)

        response = self.client.get(self.url, {"page": 9999})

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
            mock.get(
                "http://localhost:8005/producttypen/api/v1/producttypen",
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

    def test_upstream_connection_error(self):
        self.client.force_login(self.user)

        with requests_mock.Mocker() as mock:
            mock.get(
                "http://localhost:8005/producttypen/api/v1/producttypen",
                exc=ConnectionError,
            )

            response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_502_BAD_GATEWAY)
        self.assertEqual(
            response.json(),
            {
                "title": "Connection error",
                "detail": "Could not connect to external service.",
                "code": "connection_error",
                "status": 502,
            },
        )
