from openbeheer.types import OBField, OBFieldType

PRODUCTTYPE_LIST_FIELDS: tuple[OBField, ...] = (
    OBField(
        name="uuid",
        type=OBFieldType.string,
    ),
    OBField(
        name="code",
        type=OBFieldType.string,
        filter_lookup="code",
    ),
    OBField(
        name="naam",
        type=OBFieldType.string,
        filter_lookup="naam",
    ),
    OBField(
        name="samenvatting",
        type=OBFieldType.text,
    ),
    OBField(
        name="aanmaak_datum",
        type=OBFieldType.string,
    ),
    OBField(
        name="gepubliceerd",
        type=OBFieldType.boolean,
        filter_lookup="gepubliceerd",
    ),
)
