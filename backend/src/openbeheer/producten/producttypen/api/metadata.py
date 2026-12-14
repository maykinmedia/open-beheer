from openbeheer.types import OBField, OBFieldType, OBOption

from .constants import DOELGROEP_CHOICES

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
        name="doelgroep",
        type=OBFieldType.string,
        options=[
            OBOption(label=str(label), value=value)
            for value, label in DOELGROEP_CHOICES
        ],
    ),
    OBField(
        name="themas",
        # TODO: change a type to something more suitable for the collection
        # when FE could support it
        type=OBFieldType.string,
    ),
    OBField(
        name="samenvatting",
        type=OBFieldType.text,
    ),
    OBField(
        name="aanmaak_datum",
        type=OBFieldType.date,
    ),
    OBField(
        name="gepubliceerd",
        type=OBFieldType.boolean,
        filter_lookup="gepubliceerd",
    ),
)
