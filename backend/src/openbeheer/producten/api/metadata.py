from collections.abc import Mapping, Sequence

from msgspec.structs import replace

from openbeheer.types import OBField


def get_fields_with_filter_values(
    metadata: Sequence[OBField],
    filters: Mapping[str, object],
) -> list[OBField]:
    """
    add filter_values to metadata based on request query params
    """
    result = []

    for field in metadata:
        lookup = field.filter_lookup

        if isinstance(lookup, str) and lookup in filters:
            field = replace(field, filter_value=filters[lookup])

        result.append(field)

    return result
