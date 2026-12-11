from typing import Literal, cast

ReadMode = Literal["ro", "rw"]

READ_MODE_VALUES: set[ReadMode] = {
    "ro",
    "rw",
}


def check_read_mode(value: str) -> ReadMode:
    if value in READ_MODE_VALUES:
        return cast(ReadMode, value)
    raise TypeError(f"Unexpected value {value!r}. Expected one of {READ_MODE_VALUES!r}")
