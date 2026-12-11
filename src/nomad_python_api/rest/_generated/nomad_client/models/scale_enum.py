from typing import Literal, cast

ScaleEnum = Literal["1/2", "1/4", "1/8", "linear", "log"]

SCALE_ENUM_VALUES: set[ScaleEnum] = {
    "1/2",
    "1/4",
    "1/8",
    "linear",
    "log",
}


def check_scale_enum(value: str) -> ScaleEnum:
    if value in SCALE_ENUM_VALUES:
        return cast(ScaleEnum, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {SCALE_ENUM_VALUES!r}"
    )
