from typing import Literal, cast

WrapModeEnum = Literal["original", "unwrap", "wrap"]

WRAP_MODE_ENUM_VALUES: set[WrapModeEnum] = {
    "original",
    "unwrap",
    "wrap",
}


def check_wrap_mode_enum(value: str) -> WrapModeEnum:
    if value in WRAP_MODE_ENUM_VALUES:
        return cast(WrapModeEnum, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {WRAP_MODE_ENUM_VALUES!r}"
    )
