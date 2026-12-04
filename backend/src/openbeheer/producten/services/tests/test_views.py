from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APITestCase

from openbeheer.accounts.tests.factories import UserFactory
from openbeheer.producten.tests.mixins import ProductTypeMixin


class CatalogiChoicesView(ProductTypeMixin, APITestCase):
    def test_not_authenticated(self):
        response = self.client.get(reverse("api:producten:services:choices"))

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_retrieve_choices(self):
        user = UserFactory.create()

        self.client.force_login(user)
        response = self.client.get(reverse("api:producten:services:choices"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = response.json()

        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["label"], "Producttypen API")
        self.assertEqual(data[0]["value"], "producttypen-service")
