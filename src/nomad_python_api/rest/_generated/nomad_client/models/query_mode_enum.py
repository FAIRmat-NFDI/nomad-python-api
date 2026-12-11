from typing import Literal, cast

QueryModeEnum = Literal["and", "or"]

QUERY_MODE_ENUM_VALUES: set[QueryModeEnum] = {
    "and",
    "or",
}


def check_query_mode_enum(value: str) -> QueryModeEnum:
    if value in QUERY_MODE_ENUM_VALUES:
        return cast(QueryModeEnum, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {QUERY_MODE_ENUM_VALUES!r}"
    )
