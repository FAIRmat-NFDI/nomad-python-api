from typing import Literal, cast

AlignEnum = Literal["center", "left", "right"]

ALIGN_ENUM_VALUES: set[AlignEnum] = {
    "center",
    "left",
    "right",
}


def check_align_enum(value: str) -> AlignEnum:
    if value in ALIGN_ENUM_VALUES:
        return cast(AlignEnum, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {ALIGN_ENUM_VALUES!r}"
    )
