from typing import Literal, cast

ResourceEnum = Literal["entries", "materials"]

RESOURCE_ENUM_VALUES: set[ResourceEnum] = {
    "entries",
    "materials",
}


def check_resource_enum(value: str) -> ResourceEnum:
    if value in RESOURCE_ENUM_VALUES:
        return cast(ResourceEnum, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {RESOURCE_ENUM_VALUES!r}"
    )
