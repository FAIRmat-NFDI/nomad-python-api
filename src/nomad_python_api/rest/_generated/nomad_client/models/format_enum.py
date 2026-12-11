from typing import Literal, cast

FormatEnum = Literal["cif", "pdb", "xyz"]

FORMAT_ENUM_VALUES: set[FormatEnum] = {
    "cif",
    "pdb",
    "xyz",
}


def check_format_enum(value: str) -> FormatEnum:
    if value in FORMAT_ENUM_VALUES:
        return cast(FormatEnum, value)
    raise TypeError(
        f"Unexpected value {value!r}. Expected one of {FORMAT_ENUM_VALUES!r}"
    )
