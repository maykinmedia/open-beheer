from drf_spectacular.utils import extend_schema_serializer
from maykin_api_clients.contrib.open_product import (
    ProductType,
    ProductTypeCreate,
)
from maykin_api_clients.contrib.open_product.product_types.product_types import (
    NestedThema,
    ProductTypeContent,
    ProductTypeParams,
)

from openbeheer.producten.types.utils import derive_struct
from openbeheer.types import DetailResponse, OBList

# Query
ProductTypeQuery = derive_struct(
    "ProductTypeQuery",
    ProductTypeParams,
    fields=(
        "page",
        "code",
        "naam",
        "naam__icontains",
        "gepubliceerd",
    ),
)

# Request
# FIXME maybe serializer for better validation messages?
ProductTypeCreateRequest = derive_struct(
    "ProductTypeCreateRequest",
    ProductTypeCreate,
    fields=(
        "naam",
        "code",
        "doelgroep",
        "thema_uuids",
    ),
)


# Response
Thema = derive_struct(
    "Thema",
    NestedThema,
    fields=("uuid", "naam"),
)

Content = derive_struct(
    "Content",
    ProductTypeContent,
    fields=("uuid", "content", "aanvullende_informatie", "labels"),
)

BASE_PRODUCTTYPE_FIELDS = (
    "uuid",
    "naam",
    "doelgroep",
    "themas",
    "code",
    "aanmaak_datum",
    "gepubliceerd",
)

BaseProductType = derive_struct(
    "BaseProductType",
    ProductType,
    fields=(
        "uuid",
        "naam",
        "doelgroep",
        "themas",
        "code",
        "aanmaak_datum",
        "gepubliceerd",
    ),
    overrides={
        "themas": list[Thema],
    },
)


ProductTypeDetail = derive_struct(
    "ProductTypeDetail",
    ProductType,
    fields=(
        *BASE_PRODUCTTYPE_FIELDS,
        "samenvatting",
        "interne_opmerkingen",
    ),
    overrides={"themas": list[Thema]},
    extra_fields={
        "content_elementen": list[Content],
    },
)


@extend_schema_serializer(many=False)
class ProductTypeList(OBList[BaseProductType]): ...


class ProductTypeDetailResponse(DetailResponse[ProductTypeDetail]): ...
