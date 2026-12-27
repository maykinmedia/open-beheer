"""Data Transfer Object types for both ZGW APIs facing side, and our frontend."""

from ._oidc import OIDCInfo
from ._open_beheer import (
    CamelCaseFieldName,
    DetailResponse,
    ExternalServiceError,
    InvalidParam,
    OBError,
    OBField,
    OBFieldType,
    OBList,
    OBOption,
    OBPagedQueryParams,
    OBPagination,
)

__all__ = [
    "OBField",
    "OBFieldType",
    "OBList",
    "OBOption",
    "OBPagedQueryParams",
    "OBPagination",
    "OIDCInfo",
    "CamelCaseFieldName",
    "ExternalServiceError",
    "DetailResponse",
    "OBError",
    "InvalidParam",
]
