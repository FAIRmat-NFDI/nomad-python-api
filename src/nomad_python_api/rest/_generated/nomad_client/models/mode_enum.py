from typing import Literal, cast

ModeEnum = Literal["date", "scientific", "separators", "standard", "time"]

MODE_ENUM_VALUES: set[ModeEnum] = {
    "date",
    "scientific",
    "separators",
    "standard",
    "time",
}


def check_mode_enum(value: str) -> ModeEnum:
    if value in MODE_ENUM_VALUES:
        return cast(ModeEnum, value)
    raise TypeError(f"Unexpected value {value!r}. Expected one of {MODE_ENUM_VALUES!r}")
