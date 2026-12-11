from typing import Literal, cast

Direction = Literal["asc", "desc"]

DIRECTION_VALUES: set[Direction] = {
    "asc",
    "desc",
}


def check_direction(value: str) -> Direction:
    if value in DIRECTION_VALUES:
        return cast(Direction, value)
    raise TypeError(f"Unexpected value {value!r}. Expected one of {DIRECTION_VALUES!r}")
