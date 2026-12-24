import re

from msgspec import ValidationError


def field_name_of_error(error: ValidationError) -> str:
    """extract field name from msgspec.ValidationError"""

    return match.group(1) if (match := re.search(r"`\$.(.*)`$", str(error))) else ""
