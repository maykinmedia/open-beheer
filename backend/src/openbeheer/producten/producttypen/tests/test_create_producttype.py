import json

import requests_mock
from requests.exceptions import ConnectionError
from rest_framework import status
from rest_framework.reverse import reverse

from openbeheer.accounts.tests.factories import UserFactory
from openbeheer.producten.tests.mixins import ProductTypeMixin
from openbeheer.utils.tests import VCRAPITestCase

THEMA_UUID = "5542dbd7-a696-4ab2-8111-7c8f2d140fba"


class ProductTypeCreateViewTests(ProductTypeMixin, VCRAPITestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.user = UserFactory.create()

    def setUp(self):
        super().setUp()

        self.url = reverse("api:producten:producttypen:producttype-list")
        self.op_url = "http://localhost:8005/producttypen/api/v1/producttypen"

    def test_not_authenticated(self):
        response = self.client.post(self.url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        if self.cassette:
            self.assertEqual(len(self.cassette.requests), 0)

    def test_create_producttype(self):
        self.client.force_login(self.user)

        data = {
            "naam": "Cursus Nederlands",
            "code": "CURSUS-NL",
            "doelgroep": "interne_organisatie",
            "themaUuids": [THEMA_UUID],
        }

        response = self.client.post(self.url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        data = response.json()

        self.assertEqual(data["naam"], "Cursus Nederlands")
        self.assertEqual(data["code"], "CURSUS-NL")
        self.assertEqual(data["doelgroep"], "interne_organisatie")
        self.assertEqual(
            data["themas"],
            [
                {
                    "uuid": THEMA_UUID,
                    "naam": "Parkeren",
                }
            ],
        )

        if self.cassette:
            self.assertEqual(len(self.cassette.requests), 1)

            request = self.cassette.requests[0]

            self.assertEqual(request.method, "POST")
            self.assertEqual(request.uri, self.op_url)

            body = json.loads(request.body)

            self.assertEqual(body["naam"], "Cursus Nederlands")
            self.assertEqual(body["code"], "CURSUS-NL")
            self.assertEqual(body["doelgroep"], "interne_organisatie")
            self.assertEqual(body["thema_uuids"], [THEMA_UUID])
            self.assertEqual(body["samenvatting"], "-")
            self.assertNotIn("content_elementen", body)

    def test_invalid_field_values(self):
        self.client.force_login(self.user)

        cases = (
            ("naam", "a" * 256),
            ("code", "invalid code"),
            ("doelgroep", "invalid"),
            ("themaUuids", ["invalid-uuid"]),
        )

        data = {
            "naam": "Cursus Nederlands",
            "code": "CURSUS-NL",
            "doelgroep": "interne_organisatie",
            "themaUuids": [THEMA_UUID],
        }

        for field, value in cases:
            with self.subTest(field=field, value=value):
                payload = data | {field: value}

                response = self.client.post(self.url, payload, format="json")

                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn("detail", response.json())

        if self.cassette:
            self.assertEqual(len(self.cassette.requests), 0)

    def test_upstream_validation_error(self):
        self.client.force_login(self.user)

        data = {
            "naam": "Cursus Nederlands",
            "code": "CURSUS-NL",
            "doelgroep": "burgers",
            "themaUuids": [THEMA_UUID],
        }

        response = self.client.post(self.url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.json()["invalidParams"],
            [
                {
                    "name": "code",
                    "code": "unique",
                    "reason": "Er bestaat al een Producttype met eenzelfde code.",
                }
            ],
        )

    def test_upstream_server_error(self):
        self.client.force_login(self.user)

        data = {
            "naam": "Cursus Nederlands",
            "code": "CURSUS-NL",
            "doelgroep": "interne_organisatie",
            "themaUuids": [THEMA_UUID],
        }

        with requests_mock.Mocker() as mock:
            mock.post(self.op_url, status_code=500)

            response = self.client.post(self.url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertEqual(
            response.json(),
            {
                "code": "http_response_error",
                "title": "HTTP response error",
                "detail": "HTTP 500 error",
                "status": 500,
            },
        )

    def test_upstream_connection_error(self):
        self.client.force_login(self.user)

        data = {
            "naam": "Cursus Nederlands",
            "code": "CURSUS-NL",
            "doelgroep": "interne_organisatie",
            "themaUuids": [THEMA_UUID],
        }

        with requests_mock.Mocker() as mock:
            mock.post(self.op_url, exc=ConnectionError)

            response = self.client.post(self.url, data, format="json")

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
