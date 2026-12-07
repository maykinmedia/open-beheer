from maykin_api_clients.contrib.open_product import ProductType
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from ...client import producttypen_client
from .serializers import ProductTypeSummarySerializer


class ProductTypeListView(APIView):
    serializer_class = ProductTypeSummarySerializer

    def get_objects(self) -> list[ProductType]:
        with producttypen_client() as client:
            response = client.ProductType.list()
            producttypes = response.results
        return producttypes

    def get(self, request: Request) -> Response:
        serializer = self.serializer_class(self.get_objects(), many=True)
        return Response(serializer.data)
