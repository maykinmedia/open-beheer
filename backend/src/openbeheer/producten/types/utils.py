from collections.abc import Sequence
from typing import Mapping

import msgspec


def derive_struct(
    name: str,
    source: type[msgspec.Struct],
    fields: Sequence[str],
    *,
    overrides: Mapping[str, object] | None = None,
    extra_fields: Mapping[str, object] | None = None,
) -> type[msgspec.Struct]:
    """
    Derive a msgspec Struct from an existing Struct.

    The derived Struct contains only the selected fields, preserving their
    type annotations, validation constraints, defaults, default factories
    and encoded field names.

    The new fields can be added with 'extra_fields' parameter.
    """
    source_fields = {field.name: field for field in msgspec.structs.fields(source)}
    overrides = overrides or {}

    selected_fields = []

    # derive existing fields
    for field_name in fields:
        field = source_fields[field_name]

        if field.default_factory is not msgspec.NODEFAULT:
            definition = msgspec.field(
                name=field.encode_name,
                default_factory=field.default_factory,
            )
        elif field.default is not msgspec.NODEFAULT:
            definition = msgspec.field(
                name=field.encode_name,
                default=field.default,
            )
        else:
            definition = msgspec.field(name=field.encode_name)

        selected_fields.append(
            (field.name, overrides.get(field_name, field.type), definition)
        )

    # add extra fields
    if extra_fields:
        selected_fields.extend(
            (field_name, field_type, msgspec.field())
            for field_name, field_type in extra_fields.items()
        )

    return msgspec.defstruct(
        name,
        selected_fields,
        kw_only=True,
    )


def convert_struct[T: msgspec.Struct](
    source: msgspec.Struct,
    target: type[T],
) -> T:
    """Convert selected attributes, omitting UNSET and unrelated fields."""
    data = {
        field.encode_name: value
        for field in msgspec.structs.fields(target)
        if (value := getattr(source, field.name, msgspec.UNSET)) is not msgspec.UNSET
    }

    return msgspec.convert(
        data,
        type=target,
        from_attributes=True,
    )
